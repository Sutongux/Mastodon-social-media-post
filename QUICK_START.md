# Quick Start Guide

## The 403 Error Issue

If you're getting a 403 Forbidden error, it's because the server needs to run **manually in your terminal** (not in a sandboxed environment).

## Solution: Run the Server Manually

### Step 1: Open Terminal
Open your Mac Terminal app.

### Step 2: Navigate to the Project
```bash
cd "/Users/shutongliu/Social Media /Mastodon-social-media-post"
```

### Step 3: Start the Server
```bash
python3 app.py
```

You should see:
```
🚀 Starting Mastodon Post Preview Server...
📱 Open your browser and go to: http://127.0.0.1:5000
```

### Step 4: Open in Browser
Open the URL shown (usually http://127.0.0.1:5000) in your browser.

## Alternative: Use Command Line (Works Immediately)

If the web interface doesn't work, use the command-line tool:

```bash
cd "/Users/shutongliu/Social Media /Mastodon-social-media-post"
python3 post_to_mastodon.py --post
```

This will post the content from `mastodon_post.md` directly to Mastodon.

## Troubleshooting

**Port already in use?**
```bash
lsof -ti:5000 | xargs kill -9
```

**Still getting 403?**
- Make sure you're running the server in Terminal (not in a sandboxed environment)
- Try a different port by setting: `export FLASK_PORT=5001`
- Check macOS firewall settings

**Can't post to Mastodon?**
- The server needs network access - run it manually in Terminal
- Your Mastodon credentials are already configured correctly

