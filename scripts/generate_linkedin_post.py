#!/usr/bin/env python3
"""
LinkedIn Content Generator - Generate post content for manual posting.

This creates engaging LinkedIn posts that you can copy and paste manually.
"""

import sys
import argparse
from datetime import datetime


def generate_post(topic, include_hashtags=True):
    """Generate a LinkedIn post about a topic."""

    # Post templates
    templates = {
        "ai": f"""🤖 Exciting News in AI Automation!

Just deployed a personal AI Employee that handles tasks, manages workflows, and even sends emails automatically.

The future of work is here - are you ready?

#AI #Automation #Technology #FutureOfWork #Innovation""",

        "productivity": f"""⚡ 5 Ways to Boost Your Productivity Today:

1. Automate repetitive tasks
2. Use AI for content creation
3. Set clear daily goals
4. Take regular breaks
5. Review and optimize weekly

Small changes = Big results! 🚀

#Productivity #WorkSmarter #Efficiency #Success""",

        "tech": f"""💡 Building with AI is easier than you think.

Just finished a project that:
- Monitors tasks automatically
- Creates execution plans
- Sends notifications
- Manages approvals

All with Python and creativity.

#Tech #Python #Coding #AI #Development""",

        "general": f"""🚀 Great things are coming!

Excited to share progress on my latest automation project. The possibilities with AI are endless.

Stay tuned for more updates!

#Innovation #Technology #AI #Automation"""
    }

    # Select template
    if topic.lower() in templates:
        content = templates[topic.lower()]
    else:
        # Generate custom post
        content = f"""🚀 {topic}

What do you think? Let me know in the comments! 👇

#AI #Automation #Technology #Innovation"""

    return content


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Generate LinkedIn post content")
    parser.add_argument("--topic", default="general", help="Post topic (ai, productivity, tech, general)")
    parser.add_argument("--custom", help="Custom post content")
    args = parser.parse_args()

    if args.custom:
        content = f"""{args.custom}

#AI #Automation #Technology"""
    else:
        content = generate_post(args.topic)

    print("\n" + "="*50)
    print("LINKEDIN POST CONTENT")
    print("="*50 + "\n")
    sys.stdout.buffer.write(content.encode('utf-8'))
    sys.stdout.buffer.write(b"\n\n")
    print("="*50)
    print("Copy the content above and paste to LinkedIn!")
    print("="*50 + "\n")

    # Save to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"linkedin_post_{timestamp}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Content saved to: {filename}")
    print("\nNext steps:")
    print("1. Copy the content above")
    print("2. Open LinkedIn")
    print("3. Create new post")
    print("4. Paste and publish!")


if __name__ == "__main__":
    main()
