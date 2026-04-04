#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Instagram Automation - Post to Instagram for free using instagrapi
====================================================================
Features:
- Upload photos/videos
- Post stories
- Auto-generate hashtags
- Track analytics
"""

import os
import sys
import time
import argparse
from datetime import datetime
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Load environment variables
possible_env_paths = [
    Path(__file__).parent.parent / ".env",
    Path.cwd() / ".env",
]

for env_path in possible_env_paths:
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()
        break

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
SOCIAL_LOG = PROJECT_ROOT / "AI_Employee_Vault" / "Reports" / "Social_Log.md"
SOCIAL_LOG.parent.mkdir(parents=True, exist_ok=True)

INSTAGRAM_MAX_CAPTION = 2200
INSTAGRAM_HASHTAGS = [
    "#AI", "#Automation", "#Tech", "#Innovation", "#FutureOfWork",
    "#Productivity", "#DigitalMarketing", "#SocialMedia", "#TechLife",
    "#AIAssistant", "#SmartAutomation", "#TechTrends", "#AutomationTools"
]


def log_social_post(platform: str, content: str, status: str, url: str = ""):
    """Log social media post to Social_Log.md."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"\n---\nPlatform: {platform}\nDate: {timestamp}\nContent: {content}\nStatus: {status}\n"
    if url:
        log_entry += f"URL: {url}\n"
    log_entry += "---\n"
    with open(SOCIAL_LOG, 'a', encoding='utf-8') as f:
        f.write(log_entry)


def generate_hashtags(count: int = 10) -> str:
    """Generate random hashtags from list."""
    import random
    selected = random.sample(INSTAGRAM_HASHTAGS, min(count, len(INSTAGRAM_HASHTAGS)))
    return " ".join(selected)


def post_to_instagram(image_path: str, caption: str = None, test_mode: bool = False) -> dict:
    """Post to Instagram using instagrapi."""
    try:
        from instagrapi import Client
        from instagrapi.exceptions import LoginRequired, ChallengeRequired

        username = os.environ.get("INSTAGRAM_USERNAME")
        password = os.environ.get("INSTAGRAM_PASSWORD")

        if not username:
            return {"success": False, "error": "INSTAGRAM_USERNAME not configured"}
        if not password:
            return {"success": False, "error": "INSTAGRAM_PASSWORD not configured"}

        print(f"[INFO] Logging into Instagram as {username}...")

        # Create client
        client = Client()

        # Login
        try:
            client.login(username, password)
            print("[INFO] Login successful!")
        except ChallengeRequired:
            print("[WARNING] Challenge required - Instagram needs additional verification")
            print("[INFO] Please complete the challenge in the Instagram app")
            print("[INFO] Then run this script again within 5 minutes")
            return {"success": False, "error": "Challenge required - complete verification in Instagram app"}
        except LoginRequired:
            print("[ERROR] Login failed - check credentials")
            return {"success": False, "error": "Login failed - check username and password"}

        # Check if test mode
        if test_mode:
            print("[TEST MODE] Would post image (test mode)")
            print(f"[TEST MODE] Image: {image_path}")
            print(f"[TEST MODE] Caption: {caption[:100] if caption else 'No caption'}...")
            client.logout()
            return {"success": True, "message": "Test mode successful - no actual post made"}

        # Check if image exists
        image_file = Path(image_path)
        if not image_file.exists():
            return {"success": False, "error": f"Image not found: {image_path}"}

        # Generate caption if not provided
        if not caption:
            caption = f"Posted via AI Employee Automation {generate_hashtags()}"
        else:
            # Add hashtags if not already present
            if not any(tag in caption for tag in INSTAGRAM_HASHTAGS[:5]):
                caption += f"\n\n{generate_hashtags()}"

        # Validate caption length
        if len(caption) > INSTAGRAM_MAX_CAPTION:
            return {"success": False, "error": f"Caption too long: {len(caption)} characters (max {INSTAGRAM_MAX_CAPTION})"}

        print(f"[INFO] Uploading photo: {image_file.name}")
        print(f"[INFO] Caption: {caption[:100]}...")

        # Upload photo
        media = client.photo_upload(
            path=str(image_file),
            caption=caption
        )

        print("[SUCCESS] Photo posted to Instagram!")

        # Get post URL
        post_url = f"https://www.instagram.com/p/{media.code}/"

        log_social_post("Instagram", caption[:100], "Success", post_url)

        # Logout
        client.logout()

        return {
            "success": True,
            "post_url": post_url,
            "media_id": media.id,
            "message": "Photo posted successfully!"
        }

    except ImportError:
        return {
            "success": False,
            "error": "instagrapi not installed. Run: pip install instagrapi"
        }
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        log_social_post("Instagram", caption[:100] if caption else "N/A", f"Failed: {error_msg}")
        return {"success": False, "error": error_msg}


def post_story(image_path: str) -> dict:
    """Post a story to Instagram."""
    try:
        from instagrapi import Client

        username = os.environ.get("INSTAGRAM_USERNAME")
        password = os.environ.get("INSTAGRAM_PASSWORD")

        if not username or not password:
            return {"success": False, "error": "Instagram credentials not configured"}

        print(f"[INFO] Posting story to Instagram as {username}...")

        client = Client()
        client.login(username, password)

        image_file = Path(image_path)
        if not image_file.exists():
            return {"success": False, "error": f"Image not found: {image_path}"}

        # Upload story
        media = client.photo_upload_to_story(
            path=str(image_file)
        )

        print("[SUCCESS] Story posted to Instagram!")

        client.logout()

        return {
            "success": True,
            "media_id": media.id,
            "message": "Story posted successfully!"
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Instagram Automation")
    parser.add_argument("--image", required=True, help="Path to image file")
    parser.add_argument("--caption", help="Caption for the post")
    parser.add_argument("--story", action="store_true", help="Post as story instead")
    parser.add_argument("--test", action="store_true", help="Test mode - don't actually post")
    args = parser.parse_args()

    print("[INSTAGRAM] Instagram Automation Starting...")
    print(f"[INSTAGRAM] Image: {args.image}")
    print(f"[INSTAGRAM] Caption: {args.caption[:100] if args.caption else 'Auto-generated'}...")

    if args.story:
        result = post_story(args.image)
    else:
        result = post_to_instagram(args.image, args.caption, test_mode=args.test)

    if result["success"]:
        print(f"[SUCCESS] {result.get('message')}")
        if result.get('post_url'):
            print(f"URL: {result['post_url']}")
        return 0
    else:
        print(f"[FAILED] {result.get('error')}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
