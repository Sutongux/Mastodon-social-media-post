// Mastodon Post Preview App

let currentPostContent = '';
let originalPostContent = '';

// Load post preview on page load
document.addEventListener('DOMContentLoaded', () => {
    loadPreview();
    
    // Event listeners
    document.getElementById('refreshBtn').addEventListener('click', resetToOriginal);
    document.getElementById('approveBtn').addEventListener('click', approveAndPost);
    
    // Chat interface
    document.getElementById('sendChatBtn').addEventListener('click', sendChatMessage);
    document.getElementById('chatInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendChatMessage();
        }
    });
    document.getElementById('toggleChatBtn').addEventListener('click', toggleChat);
    
    // Update character count as user types
    const postEditor = document.getElementById('postContent');
    postEditor.addEventListener('input', updateCharacterCount);
});

async function loadPreview() {
    const postContentEl = document.getElementById('postContent');
    const postMetaEl = document.getElementById('postMeta');
    
    // Show loading state
    postContentEl.value = 'Loading post content...';
    postContentEl.disabled = true;
    postMetaEl.style.display = 'none';
    
    try {
        const response = await fetch('/api/post/preview');
        const data = await response.json();
        
        if (data.success) {
            originalPostContent = data.content;
            currentPostContent = data.content;
            postContentEl.value = data.content;
            postContentEl.disabled = false;
            
            // Update character count
            updateCharacterCount();
            
            // Update metadata
            if (data.metadata) {
                document.getElementById('metaTheme').textContent = data.metadata.theme || 'N/A';
                document.getElementById('metaTone').textContent = data.metadata.tone || 'N/A';
                
                if (data.metadata.hashtags && Array.isArray(data.metadata.hashtags)) {
                    document.getElementById('metaHashtags').textContent = data.metadata.hashtags.join(' ');
                } else {
                    document.getElementById('metaHashtags').textContent = 'N/A';
                }
                
                postMetaEl.style.display = 'block';
            }
            
            showStatus('Post loaded successfully. You can edit it below.', 'success');
        } else {
            throw new Error(data.error || 'Failed to load preview');
        }
    } catch (error) {
        postContentEl.value = `Error: ${error.message}`;
        postContentEl.disabled = true;
        showStatus(`Error loading preview: ${error.message}`, 'error');
    }
}

function resetToOriginal() {
    const postContentEl = document.getElementById('postContent');
    postContentEl.value = originalPostContent;
    currentPostContent = originalPostContent;
    updateCharacterCount();
    showStatus('Post reset to original content', 'info');
}

function updateCharacterCount() {
    const postContentEl = document.getElementById('postContent');
    const charCountEl = document.getElementById('charCount');
    const characterCountEl = document.getElementById('characterCount');
    
    // Update current content
    currentPostContent = postContentEl.value;
    
    // Update character count
    const charCount = currentPostContent.length;
    charCountEl.textContent = charCount;
    
    // Update character count styling
    characterCountEl.classList.remove('warning', 'error');
    if (charCount > 500) {
        characterCountEl.classList.add('warning');
    }
    if (charCount > 5000) {
        characterCountEl.classList.add('error');
    }
}

async function approveAndPost() {
    const approveBtn = document.getElementById('approveBtn');
    const postContentEl = document.getElementById('postContent');
    
    // Get current content from textarea
    const contentToPost = postContentEl ? postContentEl.value : currentPostContent;
    
    if (!contentToPost || contentToPost.trim() === '') {
        showStatus('❌ Error: Post content is empty. Please add some content before posting.', 'error');
        return;
    }
    
    // Disable button and show loading
    approveBtn.disabled = true;
    approveBtn.textContent = '⏳ Posting...';
    
    try {
        const response = await fetch('/api/post/submit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                content: contentToPost
            })
        });
        
        // Check if response is ok
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ error: `HTTP ${response.status}: ${response.statusText}` }));
            throw new Error(errorData.error || `HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            showStatus(
                `✅ ${data.message} View post: ${data.status_url || 'Check your Mastodon account'}`,
                'success'
            );
            approveBtn.textContent = '✅ Posted Successfully!';
            
            // Optionally open the post in a new tab
            if (data.status_url) {
                setTimeout(() => {
                    window.open(data.status_url, '_blank');
                }, 1000);
            }
        } else {
            throw new Error(data.error || 'Failed to post');
        }
    } catch (error) {
        console.error('Posting error:', error);
        showStatus(`❌ Error posting: ${error.message}`, 'error');
        approveBtn.textContent = '✅ Approve & Post to Mastodon';
        approveBtn.disabled = false;
    }
}

function showStatus(message, type = 'info') {
    const statusEl = document.getElementById('statusMessage');
    statusEl.textContent = message;
    statusEl.className = `status-message ${type}`;
    statusEl.style.display = 'block';
    
    // Auto-hide after 5 seconds for success messages
    if (type === 'success') {
        setTimeout(() => {
            statusEl.style.display = 'none';
        }, 5000);
    }
}

// Chat functions
function toggleChat() {
    const chatContainer = document.getElementById('chatContainer');
    const toggleBtn = document.getElementById('toggleChatBtn');
    
    if (chatContainer.classList.contains('collapsed')) {
        chatContainer.classList.remove('collapsed');
        toggleBtn.textContent = '−';
    } else {
        chatContainer.classList.add('collapsed');
        toggleBtn.textContent = '+';
    }
}

async function sendChatMessage() {
    const chatInput = document.getElementById('chatInput');
    const sendBtn = document.getElementById('sendChatBtn');
    const messagesContainer = document.getElementById('chatMessages');
    
    const userMessage = chatInput.value.trim();
    if (!userMessage) return;
    
    // Add user message to chat
    addChatMessage(userMessage, 'user');
    chatInput.value = '';
    sendBtn.disabled = true;
    
    // Show typing indicator
    const typingId = addTypingIndicator();
    
    try {
        const response = await fetch('/api/chat/improve', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                feedback: userMessage,
                current_post: currentPostContent
            })
        });
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator(typingId);
        
        if (data.success) {
            // Add bot response
            addChatMessage(data.suggestion, 'bot');
            
            // If there's an improved version, offer to apply it
            if (data.improved_post) {
                addApplySuggestionButton(data.improved_post);
            }
        } else {
            addChatMessage(`Sorry, I encountered an error: ${data.error}`, 'bot');
        }
    } catch (error) {
        removeTypingIndicator(typingId);
        addChatMessage(`Error: ${error.message}`, 'bot');
    } finally {
        sendBtn.disabled = false;
    }
}

function addChatMessage(message, type) {
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${type}-message`;
    
    const content = document.createElement('div');
    content.className = 'message-content';
    
    if (type === 'bot') {
        content.innerHTML = `<strong>AI Assistant:</strong> ${escapeHtml(message)}`;
    } else {
        content.textContent = message;
    }
    
    messageDiv.appendChild(content);
    messagesContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addTypingIndicator() {
    const messagesContainer = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-message bot-message';
    typingDiv.id = 'typing-indicator';
    
    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.innerHTML = '<span></span><span></span><span></span>';
    
    typingDiv.appendChild(indicator);
    messagesContainer.appendChild(typingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    
    return 'typing-indicator';
}

function removeTypingIndicator(id) {
    const indicator = document.getElementById(id);
    if (indicator) {
        indicator.remove();
    }
}

function addApplySuggestionButton(improvedPost) {
    const messagesContainer = document.getElementById('chatMessages');
    const buttonDiv = document.createElement('div');
    buttonDiv.className = 'chat-message bot-message';
    
    const button = document.createElement('button');
    button.className = 'btn btn-primary';
    button.style.marginTop = '10px';
    button.textContent = '✨ Apply This Improvement';
    button.onclick = () => applySuggestion(improvedPost);
    
    buttonDiv.appendChild(button);
    messagesContainer.appendChild(buttonDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function applySuggestion(improvedPost) {
    const postEditor = document.getElementById('postContent');
    postEditor.value = improvedPost;
    currentPostContent = improvedPost;
    updateCharacterCount();
    showStatus('Improved version applied to post editor!', 'success');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

