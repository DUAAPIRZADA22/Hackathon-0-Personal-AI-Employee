---
description: Post content to Facebook and Instagram using Meta APIs.
arguments:
  - name: platform
    description: The platform to post to (facebook or instagram)
    type: string
    required: true
  - name: content
    description: The post content (text for Facebook, caption for Instagram)
    type: string
    required: true
  - name: image
    description: Path to image file (required for Instagram)
    type: string
    required: false
---

# Social Meta Skill

Posts content to Facebook and Instagram using Meta APIs.

## Features
- Facebook: Text posts with optional images
- Instagram: Image posts with caption (image required)
- Validates inputs before posting
- Saves logs to logs/social.log

## Usage

### Facebook post:
```
/social-meta facebook "Your post content here"
```

### Instagram post:
```
/social-meta instagram "Your caption here" --image path/to/image.jpg
```

## Environment Variables Required

- FACEBOOK_APP_ID - Your Facebook App ID
- FACEBOOK_APP_SECRET - Your Facebook App Secret
- FACEBOOK_ACCESS_TOKEN - Your Facebook Access Token
- FACEBOOK_PAGE_ID - Your Facebook Page ID
- INSTAGRAM_USER_ID - Your Instagram User ID
- INSTAGRAM_ACCESS_TOKEN - Your Instagram Access Token

## Implementation

The skill validates inputs and posts using the social-mcp server.
