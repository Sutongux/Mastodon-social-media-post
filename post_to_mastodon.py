#!/usr/bin/env python3
"""
Mastodon Post Script
Posts content to Mastodon using the Mastodon.py library
"""

from mastodon import Mastodon
import os
from pathlib import Path

# Configuration
# Priority: config file > environment variables > defaults
MASTODON_INSTANCE_URL = os.getenv('MASTODON_INSTANCE_URL', 'https://mastodon.social')
ACCESS_TOKEN = os.getenv('MASTODON_ACCESS_TOKEN', 'Rx8xnuc1QnRuWxmXVpvTtlhcCYlhx6LhtE3LTvtsBiE')

# Try to load from config file if it exists
config_path = Path(__file__).parent / 'mastodon_config.py'
if config_path.exists():
    try:
        import mastodon_config
        MASTODON_INSTANCE_URL = getattr(mastodon_config, 'MASTODON_INSTANCE_URL', MASTODON_INSTANCE_URL)
        ACCESS_TOKEN = getattr(mastodon_config, 'ACCESS_TOKEN', ACCESS_TOKEN)
    except ImportError:
        pass

def post_to_mastodon(content, visibility='public'):
    """
    Post content to Mastodon
    
    Args:
        content: The text content to post (max 500 chars recommended, but can be longer on some instances)
        visibility: 'public', 'unlisted', 'private', or 'direct'
    
    Returns:
        The posted status object
    """
    if not MASTODON_INSTANCE_URL or not ACCESS_TOKEN:
        raise ValueError("MASTODON_INSTANCE_URL and MASTODON_ACCESS_TOKEN must be set")
    
    # Initialize Mastodon client
    mastodon = Mastodon(
        access_token=ACCESS_TOKEN,
        api_base_url=MASTODON_INSTANCE_URL
    )
    
    # Post the status
    status = mastodon.status_post(
        content,
        visibility=visibility
    )
    
    return status

def read_post_content(file_path='mastodon_post.md'):
    """
    Read the post content from the markdown file
    Extracts the post text (everything before the --- separator)
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Post file not found: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract post content (everything before the first ---)
    post_content = content.split('---')[0].strip()
    
    # Remove the markdown header if present
    if post_content.startswith('# Mastodon Post'):
        lines = post_content.split('\n')
        post_content = '\n'.join(lines[1:]).strip()
    
    return post_content

if __name__ == '__main__':
    import sys
    
    # Read post content
    try:
        post_text = read_post_content()
        print(f"Post content ({len(post_text)} characters):")
        print("-" * 50)
        print(post_text)
        print("-" * 50)
        
        # Confirm before posting
        if len(sys.argv) > 1 and sys.argv[1] == '--post':
            print("\nPosting to Mastodon...")
            status = post_to_mastodon(post_text)
            print(f"✅ Posted successfully!")
            print(f"Status URL: {status['url']}")
        else:
            print("\n⚠️  Preview mode. To actually post, run:")
            print("   python post_to_mastodon.py --post")
            print("\nOr set environment variables:")
            print("   export MASTODON_INSTANCE_URL='https://your-instance.com'")
            print("   export MASTODON_ACCESS_TOKEN='your-token'")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

