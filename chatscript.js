const chatWindow = document.getElementById('chat-window');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const suggestionsDiv = document.getElementById('suggestions');

// Add message
function addMessage(text, sender) {
    const msg = document.createElement('div');
    msg.className = `message ${sender}`;

    // Check for long content (news or code)
    if(text.includes("|")) {
        const card = document.createElement('div');
        card.className = 'card';
        card.innerText = text;
        msg.appendChild(card);
    } else {
        msg.innerText = text;
    }

    const ts = document.createElement('div');
    ts.className = 'timestamp';
    ts.innerText = new Date().toLocaleTimeString();
    msg.appendChild(ts);

    chatWindow.appendChild(msg);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

// Typing indicator
function showTyping() {
    const typing = document.createElement('div');
    typing.className = 'message bot typing';
    typing.id = 'typing';
    typing.innerText = 'JARVIS is typing...';
    chatWindow.appendChild(typing);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}
function removeTyping() { const t = document.getElementById('typing'); if(t) t.remove(); }

// Suggestions
const suggestionList = ["Weather in Delhi", "Top News", "Define Python", "Calculate 5+7"];
function showSuggestions() {
    suggestionsDiv.innerHTML = '';
    suggestionList.forEach(s => {
        const btn = document.createElement('button');
        btn.className = 'suggestion-btn';
        btn.innerText = s;
        btn.onclick = () => { userInput.value = s; sendMessage(); };
        suggestionsDiv.appendChild(btn);
    });
}

// Send message
function sendMessage() {
    const query = userInput.value.trim();
    if(!query) return;
    addMessage(query,'user');
    userInput.value = '';
    showTyping();
    fetch('/ask', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({query})
    }).then(res => res.json())
    .then(data => {
        removeTyping();
        addMessage(data.response,'bot');
    }).catch(err => {
        removeTyping();
        addMessage("Error connecting to server.",'bot');
        console.error(err);
    });
}

// Enter key
userInput.addEventListener('keypress', e => { if(e.key==='Enter') sendMessage(); });

// Initialize
showSuggestions();
