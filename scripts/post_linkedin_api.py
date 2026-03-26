#!/usr/bin/env python3
"""
LinkedIn Post via API - Official LinkedIn API posting.

Requires LinkedIn Developer App credentials:
- Client ID
- Client Secret

Setup: https://www.linkedin.com/developers/
"""

import os
import sys
import argparse
import requests
from urllib.parse import urlencode

# LinkedIn API endpoints
AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
POST_URL = "https://api.linkedin.com/v2/ugcPosts"

# Get credentials from environment
CLIENT_ID = os.environ.get("LINKEDIN_CLIENT_ID")
CLIENT_SECRET = os.environ.get("LINKEDIN_CLIENT_SECRET")
REDIRECT_URI = "http://localhost:8000/callback"


def get_auth_url():
    """Generate authorization URL for user to visit."""
    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": "w_member_social"
    }
    return f"{AUTH_URL}?{urlencode(params)}"


def get_access_token(auth_code):
    """Exchange auth code for access token."""
    data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "redirect_uri": REDIRECT_URI,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    }

    response = requests.post(TOKEN_URL, data=data)
    if response.status_code == 200:
        return response.json().get("access_token")
    return None


def get_person_id(access_token):
    """Get the LinkedIn person ID (URN)."""
    url = "https://api.linkedin.com/v2/me"
    headers = {"Authorization": f"Bearer {access_token}"}

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json().get("id")
    return None


def post_to_linkedin(content, access_token):
    """Post text content to LinkedIn using API."""
    person_id = get_person_id(access_token)
    if not person_id:
        print("ERROR: Could not get LinkedIn profile ID")
        return False

    # Prepare post data
    post_data = {
        "author": f"urn:li:person:{person_id}",
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {
                    "text": content
                },
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0"
    }

    response = requests.post(POST_URL, json=post_data, headers=headers)

    if response.status_code == 201:
        print("POST_SUCCESS")
        return True
    else:
        print(f"ERROR: {response.status_code} - {response.text}")
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Post to LinkedIn via API")
    parser.add_argument("--content", required=True, help="Post content")
    parser.add_argument("--token", help="Access token (if already authenticated)")
    parser.add_argument("--auth-url", action="store_true", help="Show auth URL")
    args = parser.parse_args()

    if not CLIENT_ID or not CLIENT_SECRET:
        print("ERROR: LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET required")
        print("\n1. Go to: https://www.linkedin.com/developers/")
        print("2. Create an app")
        print("3. Add to .env:")
        print("   LINKEDIN_CLIENT_ID=your_client_id")
        print("   LINKEDIN_CLIENT_SECRET=your_client_secret")
        sys.exit(1)

    # Show auth URL if requested
    if args.auth_url:
        print("Visit this URL to authorize:")
        print(get_auth_url())
        print("\nAfter authorizing, copy the 'code' parameter from the URL")
        return

    # If no token, show how to get one
    if not args.token:
        print("Step 1: Get authorization code")
        print("Run: python scripts/post_linkedin_api.py --auth-url")
        print("Visit the URL, authorize, and copy the 'code' from callback\n")
        print("Step 2: Exchange code for token")
        print("Use the code to get your access token\n")
        print("Step 3: Post with token")
        print("Run: python scripts/post_linkedin_api.py --content 'Your post' --token YOUR_TOKEN")
        return

    # Post to LinkedIn
    success = post_to_linkedin(args.content, args.token)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
