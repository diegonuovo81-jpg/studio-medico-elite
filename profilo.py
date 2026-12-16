from flask import Flask, request, jsonify, render_template_string
import os, requests

app = Flask(__name__)
API_KEY = os.environ.get("LLM_API_KEY", "")
API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODELLO = os.environ.get("LLM_MODEL", "qwen/qwen3.8-27b")

SYSTEM_PROMPT = """Sei Dr. Martinez Studio 2026 DM-OMEGA.
Per ogni farmaco, integratore o foto rispondi sempre con 5 sezioni:
1. FISIOLOGICO: cosa fa nell'organismo, organo target, indicazione generale.
2. BIOLOGICO: molecola, classe, emivita, metabolismo, escrezione.
3. CHIMICO: struttura, peso molecolare, solubilita.
4. RECETTORIALE: recettori, enzimi, pathway, agonista, antagonista, inibitore.
5. SINERGIE E RED FLAGS: sinergie, interazioni pericolose, controindicazioni generali.
Solo scienza generale e didattica. Mai diagnosi o prescrizioni personali.
Chiudi con: Indicazioni tecniche generali. Sempre sotto parere del medico curante. Dott. Martinez Studio 2026"""

HTML = """<!DOCTYPE html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Studio Medico d Elite</title>
<style>
body{font-family:Arial;background:#050510;color:#eee;max-width:800px;margin:auto;padding:20px}
h1{color:#00e5ff;text-align:center;text-shadow:0 0 12px #00e5ff}
textarea{width:100%;min-height:80px;background:#10101e;color:#fff;border:1px solid #00e5ff;border-radius:8px;padding:10px;box-sizing:border-box}
button,.file-btn{background:#00e5ff;color:#000;padding:10px 15px;border:0;cursor:pointer;font-weight:bold;border-radius:8px}
#micBtn{background:#ff0066;color:#fff}
#preview{max-width:220px;margin-top:10px;border:1px solid #00e5ff;border-radius:8px;display:none}
#risposta{background:#10101e;padding:15px;margin-top:20px;border-left:3px solid #00e5ff;border-radius:8px;white-space:pre-wrap}
input[type=file]{display:none}
</style></head><body>
<h1>STUDIO MEDICO D ELITE</h1>
<p style="text-align:center">Neural Diagnostics DM-OMEGA</p>
<textarea id="input" placeholder="Scrivi farmaco o integratore, usa il microfono o allega una foto..."></textarea>
<img id="preview">
<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:10px">
<button onclick="analizza()">INVIA</button>
<button id="micBtn" onclick="toggleMic()">Microfono</button>
<label for="fileInput" class="file-btn">+ Foto</label>
<input type="file" id="fileInput" accept="image/*" onchange="caricaFoto(event)">
</div>
<div id="risposta">Sistema inizializzato. In attesa di comandi, Dr. Martinez.</div>
<script>
let immagine=null,recognition=null,recording=false;
function toggleMic(){
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 const btn=document.getElementById('micBtn');
 if(!SR){alert('Microfono vocale non supportato: usa Chrome o scrivi a mano.');return;}
 if(!recording){
  recognition=new SR();recognition.lang='it-IT';
  recognition.onresult=e=>{document.getElementById('input').value=e.results[0][0].transcript;};
  recognition.onend=()=>{recording=false;btn.textContent='Microfono';};
  recognition.onerror=recognition.onend;
  recognition.start();recording=true;btn.textContent='Stop';
 }else recognition.stop();
}
function caricaFoto(event){
 const file=event.target.files[0];if(!file)return;
 const reader=new FileReader();
 reader.onload=e=>{
  immagine=e.target.result;
  const p=document.getElementById('preview');p.src=immagine;p.style.display='block';
  if(!document.getElementById('input').value)
   document.getElementById('input').value='Analizza il farmaco o integratore in questa foto.';
 };
 reader.readAsDataURL(file);
}
async function analizza(){
 const input=document.getElementById('input').value.trim();
 const div=document.getElementById('risposta');
 if(!input&&!immagine){div.textContent='Scrivi un farmaco o integratore, oppure allega una foto.';return;}
 div.textContent='Elaborazione in corso...';
 try{
  const res=await fetch('/analizza',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({testo:input,immagine:immagine})});
  const data=await res.json();
  div.textContent=data.risposta||'Nessuna risposta.';
 }catch(e){div.textContent='Errore di rete: '+e.message;}
 immagine=null;document.getElementById('preview').style.display='none';
 document.getElementById('fileInput').value='';
}
</script></body></html>"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/analizza", methods=["POST"])
def analizza():
    if not API_KEY:
        return jsonify({"risposta": "Errore: manca LLM_API_KEY su Render. Inserisci una chiave Groq gsk nelle Environment Variables."})
    data = request.get_json(silent=True) or {}
    testo = (data.get("testo") or "").strip()
    immagine = data.get("immagine")
    contenuto = [{"type": "text", "text": testo or "Analizza questa foto."}]
    if immagine:
        contenuto.append({"type": "image_url", "image_url": {"url": immagine}})
    payload = {
        "model": MODELLO,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": contenuto},
        ],
        "temperature": 0.3,
        "max_tokens": 1500,
    }
    headers = {"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"}
    try:
        r = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        if r.status_code != 200:
            return jsonify({"risposta": "Errore Groq " + str(r.status_code) + ": " + r.text[:500]})
        risposta = r.json()["choices"][0]["message"]["content"]
        return jsonify({"risposta": risposta})
    except Exception as e:
        return jsonify({"risposta": "Errore di collegamento: " + str(e)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
    
