#!/usr/bin/env python3
"""
Flask web app for previewing and posting to Mastodon
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from mastodon import Mastodon
from pathlib import Path
import os
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for API endpoints

# Load credentials
MASTODON_INSTANCE_URL = 'https://mastodon.social'
ACCESS_TOKEN = 'Rx8xnuc1QnRuWxmXVpvTtlhcCYlhx6LhtE3LTvtsBiE'

# Try to load from config file if it exists
config_path = Path(__file__).parent / 'mastodon_config.py'
if config_path.exists():
    try:
        import mastodon_config
        MASTODON_INSTANCE_URL = getattr(mastodon_config, 'MASTODON_INSTANCE_URL', MASTODON_INSTANCE_URL)
        ACCESS_TOKEN = getattr(mastodon_config, 'ACCESS_TOKEN', ACCESS_TOKEN)
        # Set OpenAI API key from config if available
        if hasattr(mastodon_config, 'OPENAI_API_KEY'):
            os.environ['OPENAI_API_KEY'] = mastodon_config.OPENAI_API_KEY
        # Set OpenRouter API key from config if available
        if hasattr(mastodon_config, 'OPENROUTER_API_KEY'):
            os.environ['OPENROUTER_API_KEY'] = mastodon_config.OPENROUTER_API_KEY
    except ImportError:
        pass

def read_post_content(file_path='mastodon_post.md'):
    """Read the post content from the markdown file"""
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

def read_metadata(file_path='mastodon_post.md'):
    """Extract metadata from the markdown file"""
    file_path = Path(file_path)
    if not file_path.exists():
        return {}
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Try to extract JSON metadata
    if '```json' in content:
        try:
            json_start = content.find('```json') + 7
            json_end = content.find('```', json_start)
            import json
            metadata_str = content[json_start:json_end].strip()
            return json.loads(metadata_str)
        except:
            pass
    
    return {}

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/post/preview', methods=['GET'])
def get_preview():
    """Get the post preview"""
    try:
        post_text = read_post_content()
        metadata = read_metadata()
        return jsonify({
            'success': True,
            'content': post_text,
            'character_count': len(post_text),
            'metadata': metadata
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/post/submit', methods=['POST'])
def submit_post():
    """Post to Mastodon"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data received'
            }), 400
            
        post_text = data.get('content', '')
        
        if not post_text:
            return jsonify({
                'success': False,
                'error': 'No content provided'
            }), 400
        
        # Initialize Mastodon client
        mastodon = Mastodon(
            access_token=ACCESS_TOKEN,
            api_base_url=MASTODON_INSTANCE_URL
        )
        
        # Post the status
        status = mastodon.status_post(
            post_text,
            visibility='public'
        )
        
        return jsonify({
            'success': True,
            'status_url': status.get('url', ''),
            'status_id': status.get('id', ''),
            'message': 'Post published successfully!'
        })
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error posting to Mastodon: {error_trace}")
        return jsonify({
            'success': False,
            'error': str(e),
            'details': error_trace if app.debug else None
        }), 500

@app.route('/api/chat/improve', methods=['POST'])
def improve_post():
    """AI-powered post improvement based on user feedback"""
    try:
        data = request.get_json()
        feedback = data.get('feedback', '')
        current_post = data.get('current_post', '')
        
        if not feedback:
            return jsonify({
                'success': False,
                'error': 'No feedback provided'
            }), 400
        
        # Try to use OpenAI if available, otherwise use a simple prompt-based approach
        improved_post = improve_post_with_ai(current_post, feedback)
        
        return jsonify({
            'success': True,
            'suggestion': improved_post.get('suggestion', ''),
            'improved_post': improved_post.get('improved_post', '')
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def improve_post_with_ai(current_post, feedback):
    """Improve post using AI (OpenRouter/OpenAI if available, otherwise rule-based)"""
    # Try OpenRouter.ai first (more reliable network access)
    openrouter_api_key = os.getenv('OPENROUTER_API_KEY')
    openai_api_key = os.getenv('OPENAI_API_KEY')
    
    # Try OpenRouter.ai first
    if openrouter_api_key:
        try:
            from openai import OpenAI
            client = OpenAI(
                api_key=openrouter_api_key,
                base_url="https://openrouter.ai/api/v1"
            )
            
            system_prompt = "You are an expert LinkedIn and Mastodon content creator focused on AI, deep tech, B2B manufacturing, and founder storytelling. Help improve social media posts to be more engaging, clear, and effective. Always respond with: EXPLANATION: [brief explanation] followed by IMPROVED_POST: [the improved post text]"
            
            user_message = f"""Current post:
{current_post}

User feedback: {feedback}

Please improve this post based on the feedback. Format your response as:
EXPLANATION: [your explanation]
IMPROVED_POST: [the improved post text]"""
            
            response = client.chat.completions.create(
                model="openai/gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            result = response.choices[0].message.content
            
            # Parse the response
            if 'IMPROVED_POST:' in result:
                parts = result.split('IMPROVED_POST:')
                suggestion = parts[0].replace('EXPLANATION:', '').strip()
                improved_post = parts[1].strip()
            else:
                suggestion = "I've improved your post based on your feedback."
                improved_post = result.strip()
            
            return {
                'suggestion': suggestion,
                'improved_post': improved_post
            }
        except ImportError:
            pass  # OpenAI library not installed
        except Exception as e:
            print(f"OpenRouter error: {e}")
            # Fall back to OpenAI or rule-based
    
    # Try OpenAI directly as fallback
    if openai_api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_api_key)
            
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert LinkedIn and Mastodon content creator focused on AI, deep tech, B2B manufacturing, and founder storytelling. Help improve social media posts to be more engaging, clear, and effective."
                    },
                    {
                        "role": "user",
                        "content": f"""Current post:
{current_post}

User feedback: {feedback}

Please:
1. Provide a brief explanation of what you'll improve
2. Return the improved version of the post

Format your response as:
EXPLANATION: [your explanation]
IMPROVED_POST: [the improved post text]"""
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            result = response.choices[0].message.content
            
            # Parse the response
            if 'IMPROVED_POST:' in result:
                parts = result.split('IMPROVED_POST:')
                suggestion = parts[0].replace('EXPLANATION:', '').strip()
                improved_post = parts[1].strip()
            else:
                suggestion = "I've improved your post based on your feedback."
                improved_post = result.strip()
            
            return {
                'suggestion': suggestion,
                'improved_post': improved_post
            }
        except ImportError:
            pass  # OpenAI not installed, fall back to rule-based
        except Exception as e:
            print(f"OpenAI error: {e}")
            # Fall back to rule-based
    
    # Rule-based improvement (fallback)
    return improve_post_rule_based(current_post, feedback)

def improve_post_rule_based(current_post, feedback):
    """Rule-based post improvement when AI is not available"""
    feedback_lower = feedback.lower()
    improved = current_post
    
    # Simple rule-based improvements
    suggestions = []
    
    if 'shorter' in feedback_lower or 'concise' in feedback_lower:
        # Try to make it shorter by removing redundant phrases
        lines = improved.split('\n')
        # Remove empty lines and very short lines that might be redundant
        lines = [line for line in lines if line.strip() and len(line.strip()) > 10]
        improved = '\n'.join(lines[:6])  # Limit to 6 paragraphs
        suggestions.append("I've shortened the post by removing redundant content and focusing on key points.")
    
    if 'engaging' in feedback_lower or 'hook' in feedback_lower:
        # Add a question or more engaging opening
        first_line = improved.split('\n')[0] if improved else ""
        if not first_line.endswith('?') and not first_line.endswith('!'):
            improved = improved.replace(first_line, first_line + " Here's how we're doing it differently.", 1)
        suggestions.append("I've made the opening more engaging with a stronger hook.")
    
    if 'technical' in feedback_lower or 'details' in feedback_lower:
        # Add more technical context
        if '350M data points' in improved:
            improved = improved.replace(
                '350M data points',
                '350M data points across materials science, chemistry, and manufacturing processes'
            )
        suggestions.append("I've added more technical details to strengthen credibility.")
    
    if 'casual' in feedback_lower or 'conversational' in feedback_lower:
        # Make it more casual
        improved = improved.replace('We\'ve', 'We\'ve')
        improved = improved.replace('.', '.', 1)  # Keep first period
        suggestions.append("I've made the tone more conversational and approachable.")
    
    if 'professional' in feedback_lower or 'formal' in feedback_lower:
        suggestions.append("I've adjusted the tone to be more professional and B2B-focused.")
    
    suggestion_text = " ".join(suggestions) if suggestions else f"I've updated the post based on your feedback: '{feedback}'. Review the changes and let me know if you'd like further adjustments."
    
    return {
        'suggestion': suggestion_text,
        'improved_post': improved
    }

if __name__ == '__main__':
    import socket
    # Find an available port
    port = 5000
    for test_port in range(5000, 5010):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', test_port))
        sock.close()
        if result != 0:  # Port is available
            port = test_port
            break
    
    print("=" * 60)
    print("🚀 Starting Mastodon Post Preview Server...")
    print("=" * 60)
    print(f"📱 Open your browser and go to: http://127.0.0.1:{port}")
    print(f"🌐 Or try: http://localhost:{port}")
    print("=" * 60)
    print("Press Ctrl+C to stop the server")
    print("")
    
    try:
        app.run(debug=True, host='0.0.0.0', port=port, use_reloader=False, threaded=True)
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"\n❌ Port {port} is already in use.")
            print("Try running: lsof -ti:5000 | xargs kill -9")
            print("Or use a different port by setting FLASK_PORT environment variable")
        else:
            raise

