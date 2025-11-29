// static/js/chat-widget.js
// Simple floating chat widget for customer support

(function() {
    // Create chat button
    const chatBtn = document.createElement('div');
    chatBtn.id = 'chat-support-btn';
    chatBtn.innerHTML = `
        <div class="chat-bubble">
            <i class="fas fa-comments" style="font-size:20px;margin-right:8px;"></i>
            <span>Bạn cần hỗ trợ gì?</span>
            <button class="chat-close-btn" title="Đóng">&times;</button>
        </div>
        <div class="chat-avatar">
            <i class="fas fa-headset" style="font-size:28px;color:white;"></i>
        </div>
    `;
    document.body.appendChild(chatBtn);

    // Create chat window (hidden by default)
    const chatWindow = document.createElement('div');
    chatWindow.id = 'chat-support-window';
    chatWindow.innerHTML = `
        <div class="chat-header">
            <i class="fas fa-headset" style="font-size:24px;margin-right:10px;"></i>
            <span>Hỗ trợ khách hàng</span>
            <button class="chat-close-btn" title="Đóng">&times;</button>
        </div>
        <div class="chat-messages" id="chat-messages"></div>
        <form class="chat-input-form">
            <input type="text" id="chat-input" placeholder="Nhập tin nhắn..." autocomplete="off" required />
            <button type="submit"><i class="fas fa-paper-plane"></i></button>
        </form>
    `;
    document.body.appendChild(chatWindow);

    // Show/hide logic
    const avatar = chatBtn.querySelector('.chat-avatar');
    const bubble = chatBtn.querySelector('.chat-bubble');
    const closeBtns = document.querySelectorAll('.chat-close-btn');
    avatar.onclick = () => {
        chatWindow.style.display = 'block';
        chatBtn.style.display = 'none';
    };
    bubble.querySelector('.chat-close-btn').onclick = () => {
        chatBtn.style.display = 'none';
    };
    chatWindow.querySelector('.chat-close-btn').onclick = () => {
        chatWindow.style.display = 'none';
        chatBtn.style.display = 'block';
    };

    // Send message
    const chatForm = chatWindow.querySelector('.chat-input-form');
    const chatInput = chatWindow.querySelector('#chat-input');
    const chatMessages = chatWindow.querySelector('#chat-messages');
    chatForm.onsubmit = function(e) {
        e.preventDefault();
        const msg = chatInput.value.trim();
        if (!msg) return;
        appendMessage('Bạn', msg, false);
        chatInput.value = '';
        // Gửi lên server
        fetch('/api/chat/send', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message: msg})
        });
    };

    // Append message
    function appendMessage(sender, text, isAdmin) {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'chat-message' + (isAdmin ? ' admin' : '');
        msgDiv.innerHTML = `<strong>${sender}:</strong> <span>${text}</span>`;
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Poll for new messages
    setInterval(() => {
        fetch('/api/chat/messages')
            .then(res => res.json())
            .then(data => {
                chatMessages.innerHTML = '';
                data.forEach(msg => {
                    appendMessage(msg.is_admin ? 'Admin' : (msg.username || 'Bạn'), msg.message, msg.is_admin);
                });
            });
    }, 2000);

    // Style
    const style = document.createElement('style');
    style.innerHTML = `
    #chat-support-btn {
        position: fixed; 
        bottom: 20px; 
        right: 20px; 
        z-index: 99999;
        display: flex; 
        flex-direction: column; 
        align-items: flex-end;
        gap: 10px;
    }
    #chat-support-btn .chat-bubble {
        background: linear-gradient(135deg, #e53935 0%, #e35d5b 100%);
        color: white; border-radius: 24px; padding: 8px 16px; margin-bottom: 8px;
        display: flex; align-items: center; box-shadow: 0 2px 8px rgba(0,0,0,0.12);
        font-size: 15px; position: relative;
        animation: fadeIn 0.5s;
    }
    #chat-support-btn .chat-bubble .chat-close-btn {
        background: none; border: none; color: white; font-size: 18px; margin-left: 8px; cursor: pointer;
        opacity: 0.7; transition: opacity 0.2s;
    }
    #chat-support-btn .chat-bubble .chat-close-btn:hover { opacity: 1; }
    #chat-support-btn .chat-avatar {
        background: linear-gradient(135deg, #e53935 0%, #e35d5b 100%);
        border-radius: 50%; 
        box-shadow: 0 4px 12px rgba(229,57,53,0.4);
        width: 60px;
        height: 60px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer; 
        transition: all 0.3s ease;
        animation: pulse 2s infinite;
    }
    #chat-support-btn .chat-avatar:hover { 
        transform: scale(1.1); 
        box-shadow: 0 6px 20px rgba(229,57,53,0.6);
    }
    @keyframes pulse {
        0%, 100% { box-shadow: 0 4px 12px rgba(229,57,53,0.4); }
        50% { box-shadow: 0 4px 20px rgba(229,57,53,0.7); }
    }
    #chat-support-window {
        position: fixed; 
        bottom: 100px; 
        right: 20px; 
        width: 360px; 
        max-width: calc(100vw - 40px);
        max-height: 550px;
        background: #fff; 
        border-radius: 16px; 
        box-shadow: 0 8px 32px rgba(0,0,0,0.25);
        z-index: 100000; 
        display: none; 
        flex-direction: column;
        animation: slideUp 0.3s ease-out;
    }
    #chat-support-window .chat-header {
        background: linear-gradient(135deg, #e53935 0%, #e35d5b 100%);
        color: white; border-radius: 16px 16px 0 0; padding: 12px 16px;
        display: flex; align-items: center; justify-content: space-between;
        font-weight: 600; font-size: 16px;
    }
    #chat-support-window .chat-header .chat-close-btn {
        background: none; border: none; color: white; font-size: 20px; cursor: pointer;
        opacity: 0.7; transition: opacity 0.2s;
    }
    #chat-support-window .chat-header .chat-close-btn:hover { opacity: 1; }
    #chat-support-window .chat-messages {
        max-height: 260px; min-height: 120px; overflow-y: auto; padding: 12px; background: #f8f9fa;
        font-size: 14px;
    }
    #chat-support-window .chat-message { margin-bottom: 8px; }
    #chat-support-window .chat-message.admin { color: #e53935; font-weight: 600; }
    #chat-support-window .chat-input-form {
        display: flex; border-top: 1px solid #eee; padding: 8px 12px; background: #fff;
    }
    #chat-support-window .chat-input-form input {
        flex: 1; border: none; outline: none; font-size: 15px; padding: 8px 10px; border-radius: 8px;
        background: #f1f3f4; margin-right: 8px;
    }
    #chat-support-window .chat-input-form button {
        background: linear-gradient(135deg, #e53935 0%, #e35d5b 100%);
        color: white; border: none; border-radius: 8px; padding: 0 16px; font-size: 18px; cursor: pointer;
        transition: background 0.2s;
    }
    @keyframes fadeIn { 
        from { opacity: 0; transform: translateY(30px);} 
        to { opacity: 1; transform: none; } 
    }
    @keyframes slideUp {
        from { opacity: 0; transform: translateY(20px) scale(0.95); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @media (max-width: 768px) {
        #chat-support-btn {
            bottom: 15px;
            right: 15px;
        }
        #chat-support-window {
            bottom: 90px;
            right: 15px;
            width: calc(100vw - 30px);
            max-height: 450px;
        }
        #chat-support-btn .chat-bubble {
            font-size: 13px;
            padding: 6px 12px;
        }
        #chat-support-btn .chat-avatar {
            width: 50px;
            height: 50px;
        }
    }
    `;
    document.head.appendChild(style);
})();
