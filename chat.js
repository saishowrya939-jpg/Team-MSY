const API_URL = "http://127.0.0.1:5000"; // backend server address

// Chat Function
async function sendMessage() {
    const message = document.getElementById("chatInput").value;
    if (!message) return;

    appendMessage("You", message, "user-msg");
    document.getElementById("chatInput").value = "";

    // Get user profile from localStorage or default to 'professional'
    const userProfile = localStorage.getItem("userProfile") || "professional";

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message, user_profile: userProfile })
        });

        const data = await response.json();
        const botReply = data.bot_response || "No response from AI.";
        appendMessage("Bot", botReply, "bot-msg");
    } catch (err) {
        appendMessage("Bot", "⚠️ Cannot connect to server.", "bot-msg");
    }
}

function appendMessage(sender, text, className) {
    const chatBox = document.getElementById("chatBox");
    const msgDiv = document.createElement("div");
    msgDiv.className = className;
    msgDiv.innerHTML = `<b>${sender}:</b> `;
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight;

    if (className === "bot-msg") {
        // Typing effect for bot
        let i = 0;
        const interval = setInterval(() => {
            msgDiv.innerHTML += text[i];
            i++;
            chatBox.scrollTop = chatBox.scrollHeight;
            if (i >= text.length) clearInterval(interval);
        }, 50);
    } else {
        msgDiv.innerHTML += text;
    }
}

// Save user profile selection to localStorage
function saveUserProfile() {
    const select = document.getElementById("userProfileSelect");
    const selectedProfile = select.value;
    localStorage.setItem("userProfile", selectedProfile);
}

// On page load, set the profile select to saved value or default
document.addEventListener("DOMContentLoaded", () => {
    const select = document.getElementById("userProfileSelect");
    const savedProfile = localStorage.getItem("userProfile") || "professional";
    if (select) {
        select.value = savedProfile;
        select.addEventListener("change", saveUserProfile);
    }
});
