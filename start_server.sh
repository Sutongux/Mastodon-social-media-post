#!/bin/bash
# Start the Mastodon Post Preview Server
# This script must be run manually in your terminal (not in sandboxed environment)

cd "$(dirname "$0")"

echo "🚀 Starting Mastodon Post Preview Server..."
echo ""
echo "📝 Make sure you're running this in your terminal (not in a sandboxed environment)"
echo ""

# Check if port 5000 is available, if not try 5001, 5002, etc.
PORT=5000
for port in {5000..5010}; do
    if ! lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        PORT=$port
        break
    fi
done

echo "🌐 Server will start on: http://127.0.0.1:$PORT"
echo "📱 Open this URL in your browser to use the interface"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Export the port for the Python script to use
export FLASK_PORT=$PORT

# Start the server
python3 app.py
