# Mastodon Social Media Post Tool

A web-based tool for creating, editing, and posting content to Mastodon with AI-powered post improvement assistance.

## Features

- ✏️ **Editable Post Editor** - Edit your post directly in the browser
- 🤖 **AI Improvement Assistant** - Get AI-powered suggestions to improve your post (OpenRouter/OpenAI)
- 📊 **Real-time Character Count** - See character count as you type
- ✅ **One-Click Posting** - Post directly to Mastodon with approval
- 🔄 **Reset to Original** - Easily revert to the original post
- 🎨 **Modern Web Interface** - Beautiful, responsive UI

## Setup

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd Mastodon-social-media-post
```

2. **Install dependencies:**
```bash
pip3 install -r requirements.txt
```

3. **Configure your credentials:**
```bash
cp mastodon_config.py.example mastodon_config.py
```

Then edit `mastodon_config.py` and add your:
- Mastodon instance URL
- Mastodon API access token
- (Optional) OpenAI or OpenRouter API keys for AI features

## Usage

### Option 1: Web Interface (Recommended)

1. Start the web server:
```bash
python3 app.py
```

2. Open your browser and go to:
```
http://127.0.0.1:5000
```

3. **Edit your post** directly in the text area
4. **Use the AI Assistant** to get feedback and improvements:
   - Type feedback like "Make it shorter", "More engaging", "Add technical details"
   - The AI will suggest improvements
   - Click "Apply This Improvement" to update your post
5. Click "Approve & Post to Mastodon" when ready

### Optional: Enhanced AI with OpenAI or OpenRouter

For better AI-powered improvements, you can use either:

**Option 1: OpenRouter.ai (Recommended - more reliable)**
```bash
export OPENROUTER_API_KEY='your-openrouter-api-key'
```
Get your key from https://openrouter.ai/

**Option 2: OpenAI directly**
```bash
export OPENAI_API_KEY='your-openai-api-key'
```

The system will try OpenRouter first, then OpenAI, then fall back to rule-based improvements.

### Important: Network Access

If posts aren't being published to Mastodon, make sure the Flask server has network access. The server needs internet connectivity to:
- Post to Mastodon
- Use AI services (OpenRouter/OpenAI)

Run the server with network permissions enabled.

### Option 2: Command Line

1. Preview the post (shows content without posting):
```bash
python3 post_to_mastodon.py
```

2. Post to Mastodon:
```bash
python3 post_to_mastodon.py --post
```

## Features

- ✏️ **Editable Post Editor** - Edit your post directly in the browser
- 🤖 **AI Improvement Assistant** - Get AI-powered suggestions to improve your post
- 📊 **Real-time Character Count** - See character count as you type
- ✅ **One-Click Posting** - Post directly to Mastodon with approval
- 🔄 **Reset to Original** - Easily revert to the original post

## Files

- `mastodon_post.md` - The post content and metadata
- `app.py` - Flask web app with AI chat assistant
- `post_to_mastodon.py` - Command-line script to post to Mastodon
- `mastodon_config.py` - API credentials (DO NOT commit to git)
- `templates/index.html` - Web interface HTML with chat
- `static/css/style.css` - Web interface styles
- `static/js/app.js` - Web interface JavaScript with chat functionality
- `requirements.txt` - Python dependencies
- `.gitignore` - Excludes config file from git

## Security Note

The `mastodon_config.py` file contains your API credentials and is excluded from git. Never share these credentials publicly.

