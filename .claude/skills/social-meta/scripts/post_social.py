#!/usr/bin/env python3
"""
Social Meta Skill - Post to Facebook and Instagram using Meta APIs.

Usage:
    python scripts/post_social.py facebook "Your post content"
    python scripts/post_social.py instagram "Your caption" --image path/to/image.jpg
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

# Load environment variables
ENV_FILE = Path(__file__).parent.parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent
SOCIAL_LOG = PROJECT_ROOT / "logs" / "social.log"
SOCIAL_LOG.parent.mkdir(parents=True, exist_ok=True)

MAX_FACEBOOK_LENGTH = 63206
MAX_INSTAGRAM_CAPTION = 2200


def validate_facebook_post(content: str) -> tuple[bool, str]:
    """Validate Facebook post content."""
    if not content or not content.strip():
        return False, "Facebook post content cannot be empty"

    if len(content) > MAX_FACEBOOK_LENGTH:
        return False, f"Post too long: {len(content)} characters (max {MAX_FACEBOOK_LENGTH})"

    return True, "OK"


def validate_instagram_post(content: str, image_path: str) -> tuple[bool, str]:
    """Validate Instagram post content."""
    if not content or not content.strip():
        return False, "Instagram caption cannot be empty"

    if len(content) > MAX_INSTAGRAM_CAPTION:
        return False, f"Caption too long: {len(content)} characters (max {MAX_INSTAGRAM_CAPTION})"

    if not image_path:
        return False, "Instagram post requires an image"

    image_file = Path(image_path)
    if not image_file.exists():
        return False, f"Image file not found: {image_path}"

    # Check valid image formats
    valid_formats = {'.jpg', '.jpeg', '.png', '.gif'}
    if image_file.suffix.lower() not in valid_formats:
        return False, f"Invalid image format: {image_file.suffix}. Use: jpg, jpeg, png, or gif"

    return True, "OK"


def log_social_post(platform: str, content: str, status: str, extra: str = ""):
    """Log social media post to social.log."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if platform.lower() == "instagram":
        log_entry = f"[{timestamp}] Platform: Instagram | Status: {status} | Caption: {content[:100]}... {extra}\n"
    else:
        log_entry = f"[{timestamp}] Platform: Facebook | Status: {status} | Content: {content[:100]}... {extra}\n"

    with open(SOCIAL_LOG, 'a', encoding='utf-8') as f:
        f.write(log_entry)


def post_facebook(content: str) -> dict:
    """Post to Facebook using Meta Graph API."""
    try:
        import requests

        access_token = os.environ.get("FACEBOOK_ACCESS_TOKEN")
        page_id = os.environ.get("FACEBOOK_PAGE_ID")

        if not access_token or access_token.startswith("your_"):
            return {"success": False, "error": "FACEBOOK_ACCESS_TOKEN not configured"}

        if not page_id:
            return {"success": False, "error": "FACEBOOK_PAGE_ID not configured"}

        url = f"https://graph.facebook.com/v19.0/{page_id}/feed"
        payload = {
            "message": content,
            "access_token": access_token
        }

        response = requests.post(url, data=payload, timeout=30)

        if response.status_code in [200, 201]:
            data = response.json()
            post_id = data.get("id")

            log_social_post("Facebook", content, "Success")

            return {
                "success": True,
                "post_id": post_id,
                "post_url": f"https://facebook.com/{post_id}"
            }
        else:
            error_msg = response.text
            log_social_post("Facebook", content, f"Failed: {error_msg}")

            return {"success": False, "error": f"HTTP {response.status_code}: {error_msg}"}

    except Exception as e:
        log_social_post("Facebook", content, f"Error: {str(e)}")
        return {"success": False, "error": str(e)}


def post_instagram(content: str, image_path: str) -> dict:
    """Post to Instagram using Meta Graph API."""
    try:
        import requests

        access_token = os.environ.get("FACEBOOK_ACCESS_TOKEN")  # Same token for IG
        user_id = os.environ.get("INSTAGRAM_USER_ID")

        if not access_token or access_token.startswith("your_"):
            return {"success": False, "error": "FACEBOOK_ACCESS_TOKEN not configured"}

        if not user_id:
            return {"success": False, "error": "INSTAGRAM_USER_ID not configured"}

        # Step 1: Create container
        container_url = f"https://graph.facebook.com/v19.0/{user_id}/media"

        with open(image_path, 'rb') as image_file:
            container_payload = {
                "caption": content,
                "access_token": access_token
            }
            files = {"image_url": image_file}

            container_response = requests.post(container_url, data=container_payload, files=files, timeout=60)

        if container_response.status_code != 200:
            error_msg = container_response.text
            log_social_post("Instagram", content, f"Container Failed: {error_msg}")
            return {"success": False, "error": f"Container creation failed: {error_msg}"}

        container_id = container_response.json().get("id")

        # Step 2: Publish container
        publish_url = f"https://graph.facebook.com/v19.0/{user_id}/media_publish"
        publish_payload = {
            "creation_id": container_id,
            "access_token": access_token
        }

        publish_response = requests.post(publish_url, data=publish_payload, timeout=30)

        if publish_response.status_code in [200, 201]:
            data = publish_response.json()
            post_id = data.get("id")

            log_social_post("Instagram", content, "Success", f"| Image: {image_path}")

            return {
                "success": True,
                "post_id": post_id,
                "post_url": f"https://instagram.com/p/{post_id}"
            }
        else:
            error_msg = publish_response.text
            log_social_post("Instagram", content, f"Publish Failed: {error_msg}")
            return {"success": False, "error": f"Publish failed: {error_msg}"}

    except Exception as e:
        log_social_post("Instagram", content, f"Error: {str(e)}")
        return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Social Meta Skill - Facebook & Instagram")
    subparsers = parser.add_subparsers(dest="platform", required=True)

    # Facebook subcommand
    facebook_parser = subparsers.add_parser("facebook", help="Post to Facebook")
    facebook_parser.add_argument("content", help="Post content")

    # Instagram subcommand
    instagram_parser = subparsers.add_parser("instagram", help="Post to Instagram")
    instagram_parser.add_argument("caption", help="Image caption")
    instagram_parser.add_argument("--image", required=True, help="Path to image file")

    args = parser.parse_args()

    content = args.content if args.platform == "facebook" else args.caption

    if args.platform == "facebook":
        # Validate Facebook post
        valid, message = validate_facebook_post(content)
        if not valid:
            print(f"[ERROR] {message}")
            return 1

        print(f"[FACEBOOK] Posting to Facebook...")
        result = post_facebook(content)

    elif args.platform == "instagram":
        # Validate Instagram post
        valid, message = validate_instagram_post(content, args.image)
        if not valid:
            print(f"[ERROR] {message}")
            return 1

        print(f"[INSTAGRAM] Posting to Instagram...")
        result = post_instagram(content, args.image)

    else:
        print(f"[ERROR] Unknown platform: {args.platform}")
        return 1

    if result["success"]:
        print(f"[SUCCESS] Posted to {args.platform.upper()}!")
        print(f"Post ID: {result.get('post_id')}")
        print(f"URL: {result.get('post_url')}")
        return 0
    else:
        print(f"[FAILED] {result.get('error')}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
