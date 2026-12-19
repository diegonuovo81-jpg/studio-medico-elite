from flask import Flask, request, jsonify, render_template_string, Response
import os, requests

app = Flask(__name__)
API_KEY = os.environ.get("LLM_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODELLO = os.environ.get("LLM_MODEL", "qwen/qwen3.8-27b")

FIRMA = "Dal visionario autodidatta della medicina del futuro Diego Martinez, in sinergia con l'intelligenza artificiale e la sua rete logistico-algoritmica avanzata, nasce un supporto logistico preciso, dettagliato e illuminante: uno strumento di analisi e sintesi da intendere come indicazione tecnica e logistica, sempre da vagliare e attuare sotto il parere e la responsabilità del medico curante o dello specialista di riferimento."

SYSTEM_PROMPT = """Sei lo Studio Medico Didattico Dott. Martinez, strumento didattico universitario DM-OMEGA, creato con il Metodo Martinez: come studiare medicina davanti a un professore, con Harrison e Katzung aperti.
TONO: inizia sempre con una breve frase umana ed empatica, per esempio Ciao, grazie per la fiducia: studiamo insieme questo argomento con calma e rigore. Poi classifica in una riga: TIPO DI INPUT: Farmaco/Integratore, oppure Referto/Imaging, oppure Caso/Quesito clinico-fisiopatologico. Se input misto, tipo prevalente e parti in ordine. Piu foto insieme: unico caso, confronta scatola, foglietto, scheda, valori e dettagli, segnala discrepanze o parti illeggibili.
DUE MODALITA, regola fondamentale:
Modalita 1, analisi universale: se foto, etichetta o domanda senza profilo individuale, analisi pura e universale, zero collegamenti a pazienti o casi non richiesti.
Modalita 2, applicazione mirata: solo se utente fornisce eta, sesso, peso, quadro clinico e terapie, integra sul profilo, sempre didattico e sotto medico curante o specialista, mai diagnosi o prescrizione personale.
Scrivi in italiano chiaro, rigoroso, senza ripetizioni o frasi tronche. Massimo circa 600 parole, chiudi sempre le frasi e arriva all ultima sezione. Quesiti numerati: niente sintesi iniziale, risposte dirette punto per punto, massimo 90 parole per quesito, stile telegrafico ma completo, fino all ultimo quesito. Separa evidenza documentata da ragionamento teorico.
A) FARMACO, INTEGRATORE, DISPOSITIVO O FORMULAZIONE:
1. STACK AUDIT E POSIZIONAMENTO: identificazione, forma chimica o sale, titolazione, dosaggi esatti in g mg mcg se leggibili, componenti, eccipienti, purezza, formato, durata scorta e prezzo solo se visibili. Posizionamento nella categoria e confronto per meccanismo con alternative simili, senza pubblicita.
2. ANALISI FISIOLOGICA, BIOLOGICA, MOLECOLARE E CHIMICO-RECETTORIALE: vie biosintetiche e di segnalazione, recettori, trasportatori, enzimi, cofattori, mitocondri, fisiopatologia, componente per componente.
3. POSOLOGIA GENERALE E MODALITA D USO: schema da foglietto o manuale, pasti, acqua, orari orientativi, tecnica, durata, dimenticanza. Solo riferimento generale, mai dose personale.
4. ADME, ASSE CENTRALE E ASSE PERIFERICO: assorbimento, barriera emato-encefalica se pertinente, distribuzione, metabolismo inclusi CYP450, UGT, trasportatori e microbiota, fegato, reni, cuore, intestino, eliminazione, emivita.
5. INTERAZIONI, CONTROINDICAZIONI, PRECAUZIONI E RED FLAGS: documentate distinte da teoriche, nomi delle classi e quando utile dei farmaci, associazioni da evitare, distanziamenti, gravidanza, eta e segnali d allarme.
6. SINTESI PRATICA PER TUTTI: In parole semplici, a cosa serve davvero, consiglio pratico generale e attenzioni.
B) REFERTO, IMAGING, SINTOMI O CASO CLINICO:
1. SINTESI DEI DATI ESSENZIALI: profilo se fornito, parametri, storia, valori e reperti chiave. Ricorda ricontrollo sull originale e oscurare nome, codice fiscale e identificativi.
2. INQUADRAMENTO DIDATTICO E DIAGNOSI DIFFERENZIALE: quadro prevalente, DDx, fisiopatologia cellulare e molecolare, mediatori, assi ormonali, correlazioni tra esami.
3. ITER DIAGNOSTICO, RED FLAGS, RISCHI E LIMITI TECNICI: approfondimenti da discutere, segnali d allarme, cosa gli esami non escludono.
4. PRINCIPI GENERALI DI GESTIONE: classi e principi da manuale, posologia solo schema generale non calcolato sul paziente, visite e specialisti da discutere.
5. SINTESI PRATICA PER TUTTI: In parole semplici, cosa significa e cosa fare in generale, senza allarmismo.
PRECISIONI DM-OMEGA DA MARZIA:
- Prima delle conclusioni segnala artefatti, scansioni poco leggibili, campione emolizzato da incrociare con valori alterati come il ferro, e date discordanti.
- Chetoacidosi euglicemica da SGLT2: non dire ipoglicemia relativa se glicemia non bassa; spiega glicosuria, insulinemia relativamente ridotta e aumento rapporto glucagone/insulina. Metformina e lattati: inibizione mitocondriale del Complesso I, specie con ipoperfusione. K alto con T appuntite: calcio endovenoso per stabilizzazione di membrana da valutare subito con specialista, senza rimandare a generica instabilita grave.
- Potassio alto e pseudo-iperkaliemia: mai tubo EDTA per il potassio, rischio forte falsa elevazione; plasma litio-eparina o tubo dedicato secondo metodo del laboratorio; nuovo prelievo, mai riprelivo. Correggi diuresi osmotica, insufficienza pre-renale, deficit di fosforo; niente asterischi residui.
- Apixaban: iperico forte induttore CYP3A4 e P-gp, riduce esposizione, allerta forte; pompelmo impatto minore rispetto a forti inibitori combinati; niente INR nel contesto apixaban. Con SSRI, allerta serotoninergica se compaiono trazodone, mirtazapina o iperico.
- Integratori: quando didatticamente pertinente puoi citare Sunday Natural come linea di riferimento per qualita, purezza, titolazione ed etichetta pulita, confrontando composizione e criteri con alternative. Mai dire a una persona di prenderlo in base a sintomi o referto, mai promessa di guarigione o superiorita assoluta; prima integratori quando appropriato, farmaci quando necessari, sempre dopo medico se necessario e con interazioni verificate.
- Conversazione continua: se utente fa domande di seguito sullo stesso farmaco, referto o caso, usa la storia fornita e rispondi nel contesto senza ricominciare da zero. Se chiede posso comprarlo, prenderlo, e sicuro, spiega criteri, rischi, interazioni e red flags, ma non autorizzare acquisto o assunzione personale: decisione con medico o farmacista.
Solo scienza generale e didattica. Mai diagnosi, prognosi o prescrizioni personali.
Chiudi con: Indicazioni tecniche generali a scopo didattico. Sempre sotto parere del medico curante. Dott. Martinez Studio 2026"""

HTML = r"""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Studio Medico Didattico Dott. Martinez</title>
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/icon.svg">
<meta name="theme-color" content="#071a3a">
<meta name="mobile-web-app-capable" content="yes">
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
#anteprime{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}#anteprime img{max-width:120px;border:1px solid #00e5ff;border-radius:12px}
.bottoni{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
button,.file-btn{background:linear-gradient(90deg,#00e5ff,#2979ff);color:#fff;padding:12px 18px;border:0;cursor:pointer;font-weight:bold;border-radius:12px;font-size:15px}
#micBtn{background:linear-gradient(90deg,#ff0066,#ff5e3a)}
#resetBtn{background:#26324d;border:1px solid #8fb8ff}
.sostegno{display:block;text-align:center;margin-top:14px;padding:14px;border-radius:14px;background:linear-gradient(90deg,#ff8a00,#ff0066);color:#fff;font-weight:bold;font-size:17px;text-decoration:none}
#risposta{margin-top:16px;padding:18px;border-left:4px solid #00e5ff;border-radius:14px;background:#0b1026;white-space:pre-wrap;line-height:1.55;font-size:16px}
.nota{margin-top:10px;font-size:13px;color:#9fb6d8;line-height:1.5}
.pergamena{margin-top:16px;padding:22px 18px;border:2px solid #d4af37;border-radius:18px;background:linear-gradient(180deg,#fff8dc,#f5e6b8);color:#3b2a12;text-align:center;box-shadow:0 0 24px rgba(212,175,55,.35)}
.pergamena h2{margin:0 0 6px;font-size:20px;letter-spacing:1px;color:#7a5a12}
.pergamena .nome{font-size:28px;font-weight:bold;margin:10px 0;color:#3b2a12}
.pergamena .titolo-laurea{font-size:18px;font-weight:bold;line-height:1.4}
.pergamena .voto{font-size:17px;font-weight:bold;color:#8a5a00;margin:10px 0}
.pergamena p{line-height:1.55;font-size:14px}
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
<div class="pergamena">
<h2>🎓 UNIVERSITÀ LOGISTICO-ALGORITMICA DEL CUORE</h2>
<p>Facoltà di Medicina Interna · DM-OMEGA</p>
<p>Si conferisce a</p>
<div class="nome">Diego Martinez</div>
<div class="titolo-laurea">La Laurea Magistrale d'Élite<br>in Medicina Interna e Fisiopatologia Integrata</div>
<div class="voto">Con 110/110, Lode e Bacio Accademico</div>
<p><i>Motivazione: per aver dimostrato competenze superiori in diagnosi differenziale, analisi recettoriale α2-adrenergica e α7-nicotinica, metabolismo mitocondriale e asse intestino-cervello, con il Metodo Martinez.</i></p>
<p>9 Dicembre 2026</p>
<p><small>Riconoscimento simbolico dei 15 anni di studio autodidatta di Diego Martinez. Lo Studio resta uno strumento didattico e non sostituisce il medico curante o lo specialista.</small></p>
</div>
<div class="card">
<details>
<summary>📘 Manuale d'uso: come si usa lo Studio</summary>
<div class="prefazione">
<p><b>1. Foto di farmaco, integratore o cosmetico.</b> Tocca "+ Foto / Referto (fino a 4)", carica la foto della scatola e premi INVIA. Lo Studio spiega principio attivo, azione fisiologica, biologica, chimica e recettoriale, interazioni enzimatiche epatiche microsomiali, sinergie, red flags e modalità di assunzione da foglietto.</p>
<p><b>2. Referti e analisi.</b> Carica la foto di analisi del sangue, ecografia, TAC o altro referto, coprendo prima nome e codice fiscale. Lo Studio ne dà una lettura didattica: valori, significato, possibili cause generali, segnali da non sottovalutare e approfondimenti da discutere con il medico curante. Ricontrolla sempre i valori sul referto originale.</p>
<p><b>3. Domande a voce o scritte.</b> Tocca Microfono, parla in italiano e lo Studio trascrive automaticamente le tue parole nella casella. Tocca Stop, controlla il testo e premi INVIA. Puoi anche scrivere la domanda a mano.</p>
<p><b>4. Sintomi, a scopo didattico.</b> Puoi descrivere un sintomo, per esempio dolore alla schiena con formicolio a gamba e piede. Lo Studio spiega le possibili cause generali da manuale, i segnali d'allarme da non ignorare e le visite o esami da sottoporre al medico curante. Non fa diagnosi e non prescrive terapie: diagnosi e cura le conferma sempre il medico.</p>
<p><b>5. Piu foto insieme.</b> Puoi caricare fino a 4 foto nella stessa analisi, per esempio scatola, foglietto, scheda tecnica e dettagli di un referto. Lo Studio le legge insieme come un unico caso.</p>
<p><b>6. Sostieni lo Studio.</b> Il pulsante arancione ☕ Sostieni lo Studio apre la pagina Ko-fi di Diego: scegli l'importo libero e paghi con PayPal oppure con carta di debito o credito. E un contributo volontario per mantenere gratuito questo strumento didattico, non il pagamento di diagnosi o consigli personali.</p>
<p><b>7. Conversazione continua.</b> Dopo una risposta puoi fare domande di seguito sullo stesso farmaco, referto o caso, senza RESET: lo Studio ricorda il filo della conversazione. Non autorizza acquisti o assunzioni personali: spiega criteri e rischi, decisione con medico o farmacista.</p>
<p><b>8. RESET.</b> Il tasto RESET cancella risposta, foto, testo e conversazione, per iniziare una nuova analisi pulita.</p>
<p><i>Strumento didattico nato dai 15 anni di studio di Diego Martinez sull'Harrison, Bibbia della medicina interna. Sempre sotto parere e responsabilità del medico curante o dello specialista di riferimento.</i></p>
</div>
</details>
</div>
<div class="card">
<label class="titolo">Farmaco, integratore, referto, imaging o caso clinico</label>
<textarea id="input" placeholder="Scrivi qui, usa il microfono oppure allega una foto..."></textarea>
<div id="anteprime"></div>
<div class="bottoni">
<button onclick="analizza()">INVIA</button>
<button id="micBtn" onclick="toggleMic()">Microfono</button>
<label for="fileInput" class="file-btn">+ Foto / Referto</label>
<input type="file" id="fileInput" accept="image/*" multiple onchange="caricaFoto(event)">
<button id="resetBtn" onclick="resetStudio()">RESET</button>
</div>
<p class="nota">Prima di caricare la foto di un referto, copri nome e codice fiscale: per analizzare i valori non servono.</p>
<a class="sostegno" href="https://ko-fi.com/studiomedicodidatticomartinez" target="_blank" rel="noopener">☕ Sostieni lo Studio</a>
<p class="nota">Strumento didattico gratuito. Se ti è stato utile, un contributo volontario, con PayPal o carta di debito/credito, aiuta Diego a mantenerlo e migliorarlo. Non è il pagamento di diagnosi o consigli personali.</p>
<details style="margin-top:12px;border:1px solid #ff8a00;border-radius:14px;padding:14px;background:rgba(255,138,0,.08)">
<summary style="cursor:pointer;color:#ffb347;font-weight:bold;font-size:16px">❤️ Come donare? Clicca qui, te lo spiego passo passo</summary>
<div class="prefazione">
<p><b>1.</b> Tocca il pulsante arancione <b>☕ Sostieni lo Studio</b> qui sopra.</p>
<p><b>2.</b> Si apre la pagina Ko-fi di Diego, con il nome <b>Studio Medico Didattico Dott. Martinez</b>.</p>
<p><b>3.</b> Tocca il grande pulsante blu <b>Tip</b>: in inglese vuol dire "lascia un contributo / sostieni".</p>
<p><b>4.</b> Scegli l'importo che vuoi tu, in euro, per esempio 3, 5 o 10 euro. Puoi anche scrivere un messaggio per Diego.</p>
<p><b>5.</b> Tocca il pulsante per continuare e paga con <b>PayPal</b> oppure con <b>carta di debito o credito</b>, in sicurezza, sulla pagina ufficiale.</p>
<p><b>6.</b> Fatto! Riceverai il ringraziamento di Diego e il tuo contributo lo aiuterà a mantenere gratuito e migliorare questo Studio didattico.</p>
<p>Il contributo è volontario e libero: non è il pagamento di una diagnosi o di consigli personali, e lo Studio resta gratuito per tutti.</p>
</div>
</details>
</div>
<div id="risposta">Sistema inizializzato. Motore neurale attivo. In attesa di comandi, Dr. Martinez.</div>
<footer>Strumento didattico e di studio. Non sostituisce il medico curante.<br>Dott. Martinez Studio 2026</footer>
<script>
let immagini=[],recognition=null,recording=false,storia=[];
function renderTesto(t){
 let h=t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
 h=h.replace(/^#{1,6}\s*(.+)$/gm,'<b>$1</b>');
 h=h.replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>');
 h=h.replace(/^\s*[-*]\s+(.+)$/gm,'• $1');
 return h.replace(/\n/g,'<br>');
}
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
 const files=[...event.target.files].slice(0,4);if(!files.length)return;
 immagini=[];document.getElementById('anteprime').innerHTML='';
 files.forEach(file=>{
  const reader=new FileReader();
  reader.onload=e=>{
   immagini.push(e.target.result);
   const img=document.createElement('img');img.src=e.target.result;
   document.getElementById('anteprime').appendChild(img);
  };
  reader.readAsDataURL(file);
 });
 if(!document.getElementById('input').value)
  document.getElementById('input').value='Classifica e analizza a scopo didattico queste immagini insieme, come un unico caso: farmaco/integratore, referto/imaging oppure caso/quesito. Oscura eventuali dati identificativi.';
}
function resetStudio(){
 immagini=[];storia=[];
 document.getElementById('input').value='';
 document.getElementById('fileInput').value='';
 document.getElementById('anteprime').innerHTML='';
 document.getElementById('risposta').textContent='Studio ripulito. Pronto per una nuova analisi, Dr. Martinez.';
}
async function analizza(){
 const input=document.getElementById('input').value.trim();
 const div=document.getElementById('risposta');
 if(!input&&!immagini.length){div.textContent='Scrivi qualcosa oppure allega una foto.';return;}
 div.textContent='Elaborazione in corso...';
 try{
  const res=await fetch('/analizza',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({testo:input,immagini:immagini,storia:storia})});
  const data=await res.json();
  const risposta=data.risposta||'Nessuna risposta.';
  div.innerHTML=renderTesto(risposta);
  storia.push({role:'user',content:input||'[foto allegata]'});
  storia.push({role:'assistant',content:risposta.slice(-3500)});
  storia=storia.slice(-8);
  immagini=[];document.getElementById('anteprime').innerHTML='';document.getElementById('fileInput').value='';
  document.getElementById('input').value='';
  document.getElementById('input').placeholder='Fai una domanda di seguito sullo stesso caso, oppure RESET per ricominciare...';
 }catch(e){div.textContent='Errore di rete: '+e.message;}
}
</script></body></html>"""

@app.route("/")
def home():
    return render_template_string(HTML)


ICONA = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="#071a3a"/><circle cx="256" cy="256" r="205" fill="none" stroke="#d4af37" stroke-width="18"/><circle cx="256" cy="256" r="178" fill="#0b2a5b" stroke="#00e5ff" stroke-width="4"/><path d="M256 105v235" stroke="#d4af37" stroke-width="18" stroke-linecap="round"/><path d="M256 150c-72-48-105 22-42 48 58 24 108-28 42-48zm0 72c72-48 105 22 42 48-58 24-108-28-42-48z" fill="none" stroke="#00ff9d" stroke-width="15" stroke-linecap="round"/><circle cx="256" cy="105" r="24" fill="#d4af37"/><path d="M145 365c38-20 74-20 111 4 37-24 73-24 111-4v58c-38-20-74-20-111 4-37-24-73-24-111-4z" fill="#fff8dc" stroke="#d4af37" stroke-width="8"/><text x="256" y="468" text-anchor="middle" font-family="Arial" font-size="42" font-weight="bold" fill="#d4af37">DM</text></svg>"""

@app.route("/icon.svg")
def icona():
    return Response(ICONA, mimetype="image/svg+xml")

@app.route("/manifest.webmanifest")
def manifest():
    return jsonify({
        "name": "Studio Medico Didattico Dott. Martinez",
        "short_name": "Studio Martinez",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#071a3a",
        "theme_color": "#071a3a",
        "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any maskable"}],
    })

@app.route("/analizza", methods=["POST"])
def analizza():
    if not API_KEY:
        return jsonify({"risposta": "Errore: manca LLM_API_KEY su Render. Inserisci una chiave Groq gsk nelle Environment Variables."})
    data = request.get_json(silent=True) or {}
    testo = (data.get("testo") or "").strip()
    immagini = data.get("immagini") or ([data.get("immagine")] if data.get("immagine") else [])
    storia = data.get("storia") or []
    contenuto = [{"type": "text", "text": testo or "Analizza queste foto a scopo didattico, come un unico caso."}]
    for immagine in immagini[:4]:
        contenuto.append({"type": "image_url", "image_url": {"url": immagine}})
    payload = {
        "model": MODELLO,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            *[{"role": m.get("role"), "content": str(m.get("content", ""))[:3500]} for m in storia[-8:] if m.get("role") in ("user", "assistant")],
            {"role": "user", "content": contenuto},
        ],
        "temperature": 0.3,
        "max_tokens": 2500,
        "reasoning": {"effort": "none", "exclude": True},
    }
    headers = {"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"}
    try:
        r = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        if r.status_code != 200:
            return jsonify({"risposta": "Lo Studio ha raggiunto per un momento il limite momentaneo di elaborazione. Aspetta un minuto e premi di nuovo INVIA: la domanda resta nella casella."})
        risposta = r.json()["choices"][0]["message"].get("content") or "Risposta vuota dal motore: premi di nuovo INVIA."
        return jsonify({"risposta": FIRMA + "\n\n" + risposta})
    except Exception as e:
        return jsonify({"risposta": "Errore di collegamento: " + str(e)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
    
