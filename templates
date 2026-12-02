<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>STUDIO MEDICO D'ÉLITE [DM-OMEGA]</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
        body {
            background: #0a0a0a; color: #00ffff; font-family: 'JetBrains Mono', monospace;
            margin: 0; padding: 20px; display: flex; flex-direction: column; align-items: center;
        }
        .header {
            text-align: center; border: 2px solid #00ffff; padding: 15px; margin-bottom: 20px;
            width: 90%; max-width: 800px; text-shadow: 0 0 10px #00ffff;
        }
        .header h1 { font-size: 1.8rem; margin: 0; }
        .header p { font-size: 0.8rem; margin: 5px 0 0 0; }
        #chat-box {
            width: 90%; max-width: 800px; height: 50vh; border: 1px solid #00ffff;
            padding: 15px; overflow-y: auto; margin-bottom: 15px; background: #000;
        }
        .input-area { width: 90%; max-width: 800px; display: flex; flex-direction: column; gap: 10px; }
        textarea {
            background: #000; border: 1px solid #00ffff; color: #00ffff; padding: 10px;
            font-family: 'JetBrains Mono', monospace; resize: vertical;
        }
        .buttons { display: flex; gap: 10px; }
        button {
            background: #00ffff; color: #000; border: none; padding: 12px;
            font-family: 'JetBrains Mono', monospace; font-weight: 700; cursor: pointer; flex-grow: 1;
        }
        button:hover { background: #fff; }
        button:disabled { background: #555; color: #999; cursor: not-allowed; }
        #file-name { font-size: 0.7rem; color: #ff00ff; text-align: center; min-height: 1rem; }
        .disclaimer { font-size: 0.7rem; color: #ff00ff; text-align: center; margin-top: 20px; max-width: 800px; }
        .user-msg { color: #fff; margin-bottom: 10px; }
        .bot-msg { color: #00ffff; margin-bottom: 15px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>STUDIO MEDICO D'ÉLITE [DM-OMEGA]</h1>
        <p>SISTEMA DI DIAGNOSTICA NEURALE & ASENP-2026 — DR. MARTINEZ</p>
    </div>

    <div id="chat-box"></div>

    <div class="input-area">
        <textarea id="user-input" rows="3" placeholder="Immetti [DM-OMEGA] seguito da comando, integratore, farmaco o valore analisi..."></textarea>
        <input type="file" id="file-input" accept="image/*,.pdf" style="display: none;">
        <div id="file-name"></div>
        <div class="buttons">
            <button id="mic-btn" onclick="toggleMic()">🎤 Microfono</button>
            <button onclick="document.getElementById('file-input').click()">📎 Allega Referto</button>
        </div>
        <button id="send-btn" onclick="sendMessage()">INVIA AL BUNKER ATOMICO</button>
    </div>
    
    <p class="disclaimer">
        Strumento di supporto tecnico-logistico. Ogni decisione diagnostica e terapeutica spetta esclusivamente al medico curante.
    </p>

    <script>
        const chatBox = document.getElementById('chat-box');
        const userInput = document.getElementById('user-input');
        const fileInput = document.getElementById('file-input');
        const fileNameDiv = document.getElementById('file-name');
        const sendBtn = document.getElementById('send-btn');
        const micBtn = document.getElementById('mic-btn');
        let recognition;
        let isRecording = false;

        // MICROFONO
        if ('webkitSpeechRecognition' in window) {
            recognition = new webkitSpeechRecognition();
            recognition.continuous = false;
            recognition.lang = 'it-IT';
            recognition.interimResults = false;
            recognition.onresult = (event) => { userInput.value += event.results[0][0].transcript; };
            recognition.onend = () => { isRecording = false; micBtn.textContent = '🎤 Microfono'; };
        } else {
            micBtn.disabled = true;
            micBtn.textContent = '🎤 Non supportato';
        }

        function toggleMic() {
            if (isRecording) {
                recognition.stop();
            } else {
                recognition.start();
                isRecording = true;
                micBtn.textContent = '🔴 Stop';
            }
        }

        // FILE
        fileInput.onchange = () => {
            fileNameDiv.textContent = fileInput.files.length > 0 ? `Allegato: ${fileInput.files[0].name}` : '';
        };

        // INVIO
        async function sendMessage() {
            const message = userInput.value.trim();
            const file = fileInput.files[0];
            if (!message && !file) return;

            sendBtn.disabled = true;
            sendBtn.textContent = 'ELABORAZIONE...';

            let userHtml = `<div class="user-msg"><b>> UTENTE:</b> ${message}`;
            if (file) userHtml += `<br>[Allegato: ${file.name}]`;
            userHtml += `</div>`;
            chatBox.innerHTML += userHtml;

            const formData = new FormData();
            formData.append('message', message);
            if (file) formData.append('file', file);

            userInput.value = '';
            fileInput.value = '';
            fileNameDiv.textContent = '';
            chatBox.innerHTML += `<div class="bot-msg"><b>> DM-OMEGA:</b> Analisi in corso nel Bunker Atomico...</div>`;
            chatBox.scrollTop = chatBox.scrollHeight;

            try {
                const response = await fetch('/ask', { method: 'POST', body: formData });
                const data = await response.json();
                chatBox.lastElementChild.innerHTML = `<b>> DM-OMEGA:</b> ${data.reply.replace(/\n/g, '<br>')}`;
            } catch (e) {
                chatBox.lastElementChild.innerHTML = `<b>> DM-OMEGA:</b> Errore di connessione al Bunker Atomico. Render free dorme, riprova tra 50s.`;
            }
            
            chatBox.scrollTop = chatBox.scrollHeight;
            sendBtn.disabled = false;
            sendBtn.textContent = 'INVIA AL BUNKER ATOMICO';
        }
    </script>
</body>
</html>
