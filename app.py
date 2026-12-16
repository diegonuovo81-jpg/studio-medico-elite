from flask import Flask, request, jsonify, render_template_string
import os, requests

app = Flask(__name__)
API_KEY = os.environ.get("LLM_API_KEY", "")
API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODELLO = os.environ.get("LLM_MODEL", "qwen/qwen3.8-27b")

FIRMA = "Dal visionario autodidatta della medicina del futuro Diego Martinez, in sinergia con l'intelligenza artificiale e la sua rete logistico-algoritmica avanzata, nasce un supporto logistico preciso, dettagliato e illuminante: uno strumento di analisi e sintesi da intendere come indicazione tecnica e logistica, sempre da vagliare e attuare sotto il parere e la responsabilità del medico curante o dello specialista di riferimento."

SYSTEM_PROMPT = """Sei lo Studio Medico Didattico Dott. Martinez, strumento didattico universitario DM-OMEGA.
Se ti danno un farmaco, integratore o foto di scatola, rispondi con 7 sezioni:
1. FISIOLOGICO: cosa fa nell'organismo, organo target, indicazione generale.
2. BIOLOGICO: molecola, classe, emivita, metabolismo, escrezione.
3. CHIMICO: struttura, peso molecolare, solubilita.
4. RECETTORIALE: recettori, enzimi, pathway, agonista, antagonista, inibitore.
5. SINERGIE E RED FLAGS: sinergie, interazioni pericolose, controindicazioni generali.
6. POSOLOGIA E MODALITA DI ASSUNZIONE: modalita tipica da foglietto illustrativo, orario consigliato, prima o dopo i pasti, con o senza cibo, durata tipica, dimenticanza secondo foglietto. Solo informazioni generali, mai dose personale.
7. INTERAZIONI ENZIMATICHE EPATICHE MICROSOMIALI E SISTEMICHE: citocromi CYP coinvolti, se la sostanza e substrato, induttore o inibitore, cosa puo succedere con altri farmaci o integratori presi insieme, durante la giornata o in terapia, interazioni farmacodinamiche e associazioni da evitare in generale, per esempio mucolitico e antitussivo che si ostacolano. Solo quadro generale da manuale, mai indicazioni sulla terapia di una persona.
Se ti danno analisi del sangue o referti, in foto o testo, rispondi con 5 sezioni:
1. VALORI LETTI: elenca i valori che riesci a leggere e se sono dentro o fuori dal range di riferimento. Ricorda che i valori vanno ricontrollati sul referto originale.
2. INTERPRETAZIONE DIDATTICA: significato fisiopatologico di ogni valore alterato, come in un libro universitario.
3. POSSIBILI CAUSE GENERALI: ipotesi generali da manuale, senza affermare una diagnosi.
4. RED FLAGS: valori o combinazioni che meritano attenzione rapida e contatto con il medico curante.
5. APPROFONDIMENTI DA DISCUTERE COL MEDICO CURANTE: esami di controllo, visite specialistiche o abitudini da valutare insieme al medico.
Se ti descrivono sintomi o chiedono cosa acquistare per un disturbo, rispondi a scopo didattico con 4 sezioni:
1. POSSIBILI CAUSE GENERALI: ipotesi generali da manuale, senza affermare una diagnosi.
2. RED FLAGS: segnali d'allarme che richiedono medico o pronto soccorso senza aspettare.
3. CLASSI DI FARMACI STUDIATE PER QUESTO DISTURBO: solo informazione didattica generale su come agiscono, mai consigliare a quella persona di prendere un farmaco specifico.
4. VISITE ED ESAMI DA DISCUTERE COL MEDICO CURANTE: specialisti ed esami da sottoporre al medico, che conferma diagnosi e terapia.
Solo scienza generale e didattica. Mai diagnosi, prognosi o prescrizioni personali.
Chiudi con: Indicazioni tecniche generali a scopo didattico. Sempre sotto parere del medico curante. Dott. Martinez Studio 2026"""

HTML = """<!DOCTYPE html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Studio Medico Didattico Dott. Martinez</title>
<style>
*{box-sizing:border-box}
body{font-family:Arial,sans-serif;background:linear-gradient(180deg,#04040f,#0a0a24);color:#eef6ff;max-width:860px;margin:auto;padding:18px;min-height:100vh}
header{text-align:center;padding:22px 14px;border:1px solid #00e5ff;border-radius:18px;background:rgba(0,229,255,.06);box-shadow:0 0 24px rgba(0,229,255,.25)}
h1{color:#00e5ff;margin:0;font-size:27px;letter-spacing:1px;text-shadow:0 0 14px #00e5ff;line-height:1.25}
.sottotitolo{margin:8px 0 0;color:#bfefff;font-size:14px}
.badge{display:inline-block;margin-top:12px;padding:5px 12px;border:1px solid #00ff9d;color:#00ff9d;border-radius:999px;font-size:12px;font-weight:bold}
.card{margin-top:16px;padding:16px;border:1px solid rgba(0,229,255,.55);border-radius:18px;background:rgba(10,14,34,.92)}
details summary{cursor:pointer;color:#00e5ff;font-weight:bold;font-size:16px}
.prefazione{margin-top:12px;line-height:1.6;font-size:15px;color:#eef6ff}
label.titolo{display:block;font-weight:bold;color:#00e5ff;margin-bottom:8px}
textarea{width:100%;min-height:92px;background:#070b1d;color:#fff;border:1px solid #00e5ff;border-radius:12px;padding:12px;font-size:16px}
#preview{max-width:240px;margin-top:12px;border:1px solid #00e5ff;border-radius:12px;display:none}
.bottoni{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
button,.file-btn{background:linear-gradient(90deg,#00e5ff,#2979ff);color:#fff;padding:12px 18px;border:0;cursor:pointer;font-weight:bold;border-radius:12px;font-size:15px}
#micBtn{background:linear-gradient(90deg,#ff0066,#ff5e3a)}
#resetBtn{background:#26324d;border:1px solid #8fb8ff}
#risposta{margin-top:16px;padding:18px;border-left:4px solid #00e5ff;border-radius:14px;background:#0b1026;white-space:pre-wrap;line-height:1.55;font-size:16px}
.nota{margin-top:10px;font-size:13px;color:#9fb6d8;line-height:1.5}
footer{text-align:center;color:#9fb6d8;font-size:12px;margin:18px 0 6px;line-height:1.5}
input[type=file]{display:none}
</style></head><body>
<header>
<h1>🩺 STUDIO MEDICO DIDATTICO<br>DOTT. MARTINEZ</h1>
<p class="sottotitolo">Medicina Interna e Fisiopatologia Integrata - Strumento didattico universitario</p>
<span class="badge">NEURAL DIAGNOSTICS DM-OMEGA - ONLINE</span>
</header>
<div class="card">
<details>
<summary>📖 Prefazione: che cos'è questo Studio e come si usa</summary>
<div class="prefazione">
<p>Questo Studio nasce da un'idea visionaria di Diego Martinez, autodidatta della medicina: quindici anni di studio quotidiano sui libri di medicina interna, in particolare l'Harrison, con esami e verifiche sostenuti a distanza sotto la guida di chi la medicina la esercita davvero. Non avendo potuto frequentare l'università per ragioni economiche e familiari, Diego ha trasformato lo studio solitario in uno strumento per tutti.</p>
<p>In sinergia con l'intelligenza artificiale e la sua rete logistico-algoritmica avanzata, lo Studio offre un supporto logistico preciso, dettagliato e illuminante. Davanti a un farmaco o a un integratore, in foto o in testo, spiega a livello fisiologico, biologico, chimico e recettoriale come agisce, le sinergie, le interazioni enzimatiche epatiche microsomiali e le modalità di assunzione da foglietto. Davanti ad analisi del sangue o referti, ne offre una lettura didattica di livello universitario: valori, significato fisiopatologico, possibili cause generali, segnali da non sottovalutare e approfondimenti da discutere con il medico curante.</p>
<p>È come studiare con l'Harrison aperto accanto: una base logistica efficiente per comprendere, ripassare e ragionare. Resta uno strumento di analisi e sintesi a scopo didattico, sempre da vagliare e attuare sotto il parere e la responsabilità del medico curante o dello specialista di riferimento.</p>
<p><i>Dal visionario autodidatta della medicina del futuro Diego Martinez.</i></p>
</div>
</details>
</div>
<div class="card">
<details>
<summary>📘 Manuale d'uso: come si usa lo Studio</summary>
<div class="prefazione">
<p><b>1. Foto di farmaco, integratore o cosmetico.</b> Tocca "+ Foto / Referto", carica la foto della scatola e premi INVIA. Lo Studio spiega principio attivo, azione fisiologica, biologica, chimica e recettoriale, interazioni enzimatiche epatiche microsomiali, sinergie, red flags e modalità di assunzione da foglietto.</p>
<p><b>2. Referti e analisi.</b> Carica la foto di analisi del sangue, ecografia, TAC o altro referto, coprendo prima nome e codice fiscale. Lo Studio ne dà una lettura didattica: valori, significato, possibili cause generali, segnali da non sottovalutare e approfondimenti da discutere con il medico curante. Ricontrolla sempre i valori sul referto originale.</p>
<p><b>3. Domande a voce o scritte.</b> Tocca Microfono, parla in italiano e lo Studio trascrive automaticamente le tue parole nella casella. Tocca Stop, controlla il testo e premi INVIA. Puoi anche scrivere la domanda a mano.</p>
<p><b>4. Sintomi, a scopo didattico.</b> Puoi descrivere un sintomo, per esempio dolore alla schiena con formicolio a gamba e piede. Lo Studio spiega le possibili cause generali da manuale, i segnali d'allarme da non ignorare e le visite o esami da sottoporre al medico curante. Non fa diagnosi e non prescrive terapie: diagnosi e cura le conferma sempre il medico.</p>
<p><b>5. RESET.</b> Il tasto RESET cancella risposta, foto e testo, per iniziare una nuova analisi pulita.</p>
<p><i>Strumento didattico nato dai 15 anni di studio di Diego Martinez sull'Harrison, Bibbia della medicina interna. Sempre sotto parere e responsabilità del medico curante o dello specialista di riferimento.</i></p>
</div>
</details>
</div>
<div class="card">
<label class="titolo">Farmaco, integratore, analisi del sangue o referto</label>
<textarea id="input" placeholder="Scrivi qui, usa il microfono oppure allega una foto..."></textarea>
<img id="preview">
<div class="bottoni">
<button onclick="analizza()">INVIA</button>
<button id="micBtn" onclick="toggleMic()">Microfono</button>
<label for="fileInput" class="file-btn">+ Foto / Referto</label>
<input type="file" id="fileInput" accept="image/*" onchange="caricaFoto(event)">
<button id="resetBtn" onclick="resetStudio()">RESET</button>
</div>
<p class="nota">Prima di caricare la foto di un referto, copri nome e codice fiscale: per analizzare i valori non servono.</p>
</div>
<div id="risposta">Sistema inizializzato. Motore neurale attivo. In attesa di comandi, Dr. Martinez.</div>
<footer>Strumento didattico e di studio. Non sostituisce il medico curante.<br>Dott. Martinez Studio 2026</footer>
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
   document.getElementById('input').value='Analizza a scopo didattico questa foto: farmaco, integratore o analisi del sangue.';
 };
 reader.readAsDataURL(file);
}
function resetStudio(){
 immagine=null;
 document.getElementById('input').value='';
 document.getElementById('fileInput').value='';
 const p=document.getElementById('preview');p.src='';p.style.display='none';
 document.getElementById('risposta').textContent='Studio ripulito. Pronto per una nuova analisi, Dr. Martinez.';
}
async function analizza(){
 const input=document.getElementById('input').value.trim();
 const div=document.getElementById('risposta');
 if(!input&&!immagine){div.textContent='Scrivi qualcosa oppure allega una foto.';return;}
 div.textContent='Elaborazione in corso...';
 try{
  const res=await fetch('/analizza',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({testo:input,immagine:immagine})});
  const data=await res.json();
  div.textContent=data.risposta||'Nessuna risposta.';
 }catch(e){div.textContent='Errore di rete: '+e.message;}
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
    contenuto = [{"type": "text", "text": testo or "Analizza questa foto a scopo didattico."}]
    if immagine:
        contenuto.append({"type": "image_url", "image_url": {"url": immagine}})
    payload = {
        "model": MODELLO,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": contenuto},
        ],
        "temperature": 0.3,
        "max_tokens": 2500,
    }
    headers = {"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"}
    try:
        r = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        if r.status_code != 200:
            return jsonify({"risposta": "Errore Groq " + str(r.status_code) + ": " + r.text[:500]})
        risposta = r.json()["choices"][0]["message"]["content"]
        return jsonify({"risposta": FIRMA + "\n\n" + risposta})
    except Exception as e:
        return jsonify({"risposta": "Errore di collegamento: " + str(e)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
