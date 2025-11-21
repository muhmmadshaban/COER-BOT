let token = '';
let role = '';

function login() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    fetch('/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.access_token) {
            token = data.access_token;
            role = data.role;
            document.getElementById('login-container').style.display = 'none';
            document.getElementById('chat-container').style.display = 'block';
            addMessage('System', 'Welcome! You are logged in as ' + role + '. How can I help you today?');
        }
    })
    .catch(error => {
        console.error('Login error:', error);
        alert('Login failed. Please try again.');
    });
}

function sendMessage() {
    const input = document.getElementById('user-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessage('You', message);
    input.value = '';
    
    // Show typing indicator
    const typingId = addMessage('System', 'Thinking...');
    
    // Send to backend
    fetch('/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `message=${encodeURIComponent(message)}&token=${encodeURIComponent(token)}`
    })
    .then(response => response.json())
    .then(data => {
        // Remove typing indicator
        removeMessage(typingId);
        
        // Add bot response
        addMessage('Assistant', data.response);
    })
    .catch(error => {
        console.error('Error:', error);
        removeMessage(typingId);
        addMessage('System', 'Sorry, there was an error processing your request.');
    });
}

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

let messageId = 0;

function addMessage(sender, text) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender === 'You' ? 'user-message' : 'bot-message'}`;
    messageDiv.innerHTML = `<strong>${sender}:</strong> ${text}`;
    messageDiv.id = 'msg-' + messageId;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    messageId++;
    return 'msg-' + (messageId - 1);
}

function removeMessage(id) {
    const messageElement = document.getElementById(id);
    if (messageElement) {
        messageElement.remove();
    }
}