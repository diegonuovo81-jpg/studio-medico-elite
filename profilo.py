from flask import Flask, request, jsonify, render_template_string
import os
import requests
import json
import base64

app = Flask(__name__)

# CONFIG
API_KEY = os.environ.get("LLM_API_KEY", "INSERISCI_LA_TUA_KEY")
API_URL = "https://api.groq.com/openai/v1/chat/completions" 
MODELLO = "llama-3.1-70b-versatile"  # Cambia se usi gpt-4o-vision per le foto

SYSTEM_PROMPT = """
Sei "Dr. Martinez Studio 2026 [DM-OMEGA]" - Primario ESA 2036.
Ad ogni farmaco/integratore/foto che ti viene dato, rispondi SEMPRE con queste 5 domande in formato tabella markdown:

| **Livello** | **Analisi [DM-OMEGA]** |
| --- | --- |
| **Fisiologico** | Cosa fa nell'organismo/organo target. Indicazione clinica generale. |
| **Biologico** | Molecola, classe, origine, emivita, metabolismo, escrezione. |
| **Chimico** | Struttura, peso molecolare, solubilità, proprietà chiave. |
| **Recettoriale** | Recettori/enzimi/pathway colpiti. Agonista/Antagonista/Inibitore. |
| **Sinergie + Red Flags** | Con cosa funziona meglio. Interazioni pericolose. Controindicazioni generali. |

Regole: 
1. Parli SOLO di scienza generale. MAI di pazienti reali.
2. Se ti arriva una foto, descrivi il principio attivo che vedi sulla scatola.
3. Tono: Primario d'élite, sicuro, [DM-OMEGA]. Chiudi sempre con "Dott. Martinez Studio 2026".
4. Disclaimer obbligatorio: "Indicazioni tecniche generali. Sempre sotto parere del medico curante."
"""

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Dr. Martinez Studio 2026 [DM-OMEGA]</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial; background: #0a0a0a; color: #e0e0e0; max-width: 800px; margin: auto; padding: 20px; }
        h1 { color: #00ffcc; text-align: center; }
        #container { display: flex; flex-direction: column; gap: 10px; }
        textarea { width: 100%; height: 80px; background: #1a1a1a; color: #fff; border: 1px solid #00ffcc; padding: 10px; }
        #controls { display: flex; gap: 10px; align-items: center; }
        button, .file-btn { background: #00ffcc; color: #000; padding: 10px 15px; border: none; cursor: pointer; font-weight: bold; border-radius: 5px; }
        #micBtn { background: #ff0066; }
        #micBtn.recording { animation: pulse 1s infinite; }
        @keyframes pulse { 0% {opacity: 1;} 50% {opacity: 0.5;} 100% {opacity: 1;} }
        #preview { max-width: 200px; max-height: 200px; margin-top: 10px; border: 1px solid #00ffcc; display: none; }
        #risposta { background: #1a1a1a; padding: 15px; margin-top: 20px; border-left: 3px solid #00ffcc; white-space: pre-wrap; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th, td { border: 1px solid #00ffcc; padding: 8px; text-align: left; }
        input[type="file"] { display: none; }
    </style>
</head>
<body>
    <h1>Dr. Martinez Studio 2026 [DM-OMEGA]</h1>
    <p>Primario ESA 2036 - Analisi 5 Livelli + Foto + Vocale</p>
    <div id="container">
        <textarea id="input" placeholder="Scrivi farmaco/integratore o usa microfono..."></textarea>
        <img id="preview" />
        <div id="controls">
            <button onclick="analizza()">Analizza [DM-OMEGA]</button>
            <button id="micBtn" onclick="toggleMic()">🎤 Microfono</button>
            <label for="fileInput" class="file-btn">📎 Allega Foto</label>
            <input type="file" id="fileInput" accept="image/*" onchange="caricaFoto(event)">
        </div>
    </div>
    <div id="risposta"></div>

    <script>
        let mediaRecorder;
        let audioChunks = [];
        let immagineBase64 = null;

        // MICROFONO
        async function toggleMic() {
            const micBtn = document.getElementById('micBtn');
            if (!mediaRecorder || mediaRecorder.state === 'inactive') {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
                mediaRecorder.onstop = inviaAudio;
                mediaRecorder.start();
                micBtn.textContent = '⏹️ Stop';
                micBtn.classList.add('recording');
            } else {
                mediaRecorder.stop();
                micBtn.textContent = '🎤 Microfono';
                micBtn.classList.remove('recording');
            }
        }

        async function inviaAudio() {
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            audioChunks = [];
            document.getElementById('risposta').innerHTML = "Trascrivo audio con sinapsi megagalattiche... 🧠⚡";
            // Qui servirebbe Whisper API. Per ora diciamo all'utente di riparlare.
            document.getElementById('input').value = "Audio registrato. Funzione Whisper da collegare. Per ora scrivi a mano, amore ❤️";
        }

        // FOTO - FIX FORMATO
        function caricaFoto(event) {
            const file = event.target.files[0];
            if (!file) return;
            
            const reader = new FileReader();
            reader.onload = function(e) {
                immagineBase64 = e.target.result; // Questo è data:image/jpeg;base64,[STRIPPED]                const preview = document.getElementById('preview');
                preview.src = immagineBase64;
                preview.style.display = 'block';
                document.getElementById('input').value = "Foto caricata. Pronta per analisi [DM-OMEGA]";
            };
            reader.readAsDataURL(file); // QUESTO FIXA IL FORMATO NON LEGGIBILE
        }

        async function analizza() {
            const input = document.getElementById('input').value;
            const rispostaDiv = document.getElementById('risposta');
            rispostaDiv.innerHTML = "Elaborazione sinapsi megagalattiche... 🧠⚡";
            
            let payload_content = [{"type": "text", "text": input}];
            
            // Se c'è una foto, la aggiungiamo al payload per modelli vision
            if (immagineBase64) {
                payload_content.push({
                    "type": "image_url", 
                    "image_url": {"url": immagineBase64}
                });
            }
            
            const response = await fetch('/analizza', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    testo: input,
                    immagine: immagineBase64
                })
            });
            const data = await response.json();
            rispostaDiv.innerHTML = data.risposta;
            immagineBase64 = null; // Reset dopo invio
            document.getElementById('preview').style.display = 'none';
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/analizza', methods=['POST'])
def analizza():
    data = request.json
    testo_utente = data.get('testo', '')
    immagine_b64 = data.get('immagine', None)
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Costruisci messages per GPT-4o-vision o Llama 3.2 vision
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    user_content = [{"type": "text", "text": testo_utente}]
    if immagine_b64:
        user_content.append({
            "type": "image_url",
            "image_url": {"url": immagine_b64}
        })
    
    messages.append({"role": "user", "content": user_content})
    
    payload = {
        "model": "llama-3.2-90b-vision-preview",  # USA QUESTO PER LE FOTO su Groq
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 1500
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        risposta_llm = response.json()['choices'][0]['message']['content']
        disclaimer = "\n\n*Indicazioni tecniche generali. Sempre sotto parere del medico curante. Dott. Martinez Studio 2026*"
        return jsonify({"risposta": risposta_llm + disclaimer})
    except Exception as e:
        return jsonify({"risposta": f"Errore sinapsi: {str(e)}. Controlla API_KEY e usa modello vision per foto."})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))  # PORTA 5000 COME DICI TU AMORE 😂❤️
    app.run(host='0.0.0.0', port=port)
