#!/usr/bin/env python3
"""
Twitter Post Skill - Post content to Twitter/X via API v2.

Usage:
    python scripts/post_twitter.py --content "Your tweet here"
    python scripts/post_twitter.py --content "Your tweet" --dry-run
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

# Load environment variables
# Try to find .env file from project root
possible_env_paths = [
    Path(__file__).parent.parent.parent / ".env",  # From skill location
    Path.cwd() / ".env",  # From current working directory
    Path(__file__).parent.parent.parent.parent / ".env",  # One level up
]

ENV_FILE = None
for path in possible_env_paths:
    if path.exists():
        ENV_FILE = path
        break

if ENV_FILE:
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()
    print(f"[INFO] Loaded .env from: {ENV_FILE}")
else:
    print("[WARNING] .env file not found")

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent
SOCIAL_LOG = PROJECT_ROOT / "AI_Employee_Vault" / "Reports" / "Social_Log.md"
SOCIAL_LOG.parent.mkdir(parents=True, exist_ok=True)

MAX_TWEET_LENGTH = 280


def validate_tweet(content: str) -> tuple[bool, str]:
    """Validate tweet content."""
    if not content or not content.strip():
        return False, "Tweet content cannot be empty"

    if len(content) > MAX_TWEET_LENGTH:
        return False, f"Tweet too long: {len(content)} characters (max {MAX_TWEET_LENGTH})"

    return True, "OK"


def log_social_post(platform: str, content: str, status: str, url: str = ""):
    """Log social media post to Social_Log.md."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    log_entry = f"""
---
Platform: {platform}
Date: {timestamp}
Content: {content}
Status: {status}
"""

    if url:
        log_entry += f"URL: {url}\n"

    log_entry += "---\n"

    with open(SOCIAL_LOG, 'a', encoding='utf-8') as f:
        f.write(log_entry)


def post_tweet(content: str) -> dict:
    """Post tweet using Twitter API v2 with OAuth 2.0 User Context."""
    try:
        import requests

        access_token = os.environ.get("TWITTER_ACCESS_TOKEN")

        if not access_token or access_token == "your-twitter-access-token":
            return {
                "success": False,
                "error": "TWITTER_ACCESS_TOKEN not configured. Please generate OAuth 2.0 tokens from Twitter Developer Portal."
            }

        url = "https://api.twitter.com/2/tweets"
        payload = {"text": content}

        # Use OAuth 2.0 Bearer Token (User Context Access Token)
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code in [200, 201]:
            data = response.json()
            tweet_id = data.get("data", {}).get("id")
            tweet_url = f"https://twitter.com/i/status/{tweet_id}"

            log_social_post("Twitter", content, "Success", tweet_url)

            return {
                "success": True,
                "tweet_id": tweet_id,
                "tweet_url": tweet_url
            }
        else:
            error_msg = response.text
            log_social_post("Twitter", content, f"Failed: {error_msg}")

            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {error_msg}"
            }

    except Exception as e:
        log_social_post("Twitter", content, f"Error: {str(e)}")
        return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Twitter Post Skill")
    parser.add_argument("--content", required=True, help="Tweet content")
    parser.add_argument("--dry-run", action="store_true", help="Validate without posting")
    args = parser.parse_args()

    content = args.content.strip()

    # Validate
    valid, message = validate_tweet(content)

    if not valid:
        print(f"[ERROR] {message}")
        return 1

    if args.dry_run:
        print(f"[DRY RUN] Tweet is valid ({len(content)} characters)")
        print(f"Content: {content}")
        return 0

    # Post tweet
    print(f"[TWITTER] Posting tweet ({len(content)} characters)...")

    result = post_tweet(content)

    if result["success"]:
        print(f"[SUCCESS] Tweet posted!")
        print(f"Tweet ID: {result.get('tweet_id')}")
        print(f"URL: {result.get('tweet_url')}")
        return 0
    else:
        print(f"[FAILED] {result.get('error')}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
