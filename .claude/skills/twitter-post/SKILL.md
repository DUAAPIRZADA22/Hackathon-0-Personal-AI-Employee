---
description: Post content to Twitter/X using the Twitter API v2.
arguments:
  - name: content
    description: The tweet content (max 280 characters)
    type: string
    required: true
---

# Twitter Post Skill

Posts content to Twitter using the Twitter API v2.

## Features
- Validates tweet content length (max 280 characters)
- Posts tweet using Twitter Bearer Token
- Saves history to AI_Employee_Vault/Reports/Social_Log.md
- Error handling with retry logic

## Usage

```
/twitter-post "Your tweet content here"
```

## Environment Variables Required

- TWITTER_BEARER_TOKEN - Your Twitter API Bearer Token
- TWITTER_API_KEY - Your Twitter API Key
- TWITTER_API_SECRET - Your Twitter API Secret

## Implementation

The skill calls the Twitter MCP server to post tweets.
