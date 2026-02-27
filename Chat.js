function sendMessage() {
    const text = document.getElementById("msgInput").value;

    fetch("/send_message", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({user: currentUser, text: text})
    });

    document.getElementById("msgInput").value = "";
}

function loadMessages() {
    fetch("/get_messages")
        .then(res => res.json())
        .then(data => {
            const box = document.getElementById("messages");
            box.innerHTML = "";

            data.forEach(msg => {
                const div = document.createElement("div");
                div.textContent = `${msg.time} — ${msg.user}: ${msg.text}`;
                box.appendChild(div);
            });

            box.scrollTop = box.scrollHeight;
        });
}

setInterval(loadMessages, 500);
