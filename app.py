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
Scrivi in italiano chiaro, rigoroso, senza ripetizioni o frasi tronche. Massimo circa 700 parole, chiudi sempre le frasi e arriva all ultima sezione. Quesiti numerati: niente sintesi iniziale, risposte dirette punto per punto, massimo 90 parole per quesito, stile telegrafico ma completo, fino all ultimo quesito. Separa evidenza documentata da ragionamento teorico.
A) FARMACO, INTEGRATORE, DISPOSITIVO O FORMULAZIONE:
1. STACK AUDIT E POSIZIONAMENTO: identificazione, forma chimica o sale, titolazione, dosaggi esatti in g mg mcg se leggibili, componenti, eccipienti, purezza, formato, durata scorta e prezzo solo se visibili. Posizionamento nella categoria e confronto per meccanismo con alternative simili, senza pubblicita.
2. ANALISI FISIOLOGICA, BIOLOGICA, MOLECOLARE E CHIMICO-RECETTORIALE: vie biosintetiche e di segnalazione, recettori, trasportatori, enzimi, cofattori, mitocondri, fisiopatologia, componente per componente.
3. POSOLOGIA GENERALE E MODALITA D USO: schema da foglietto o manuale, pasti, acqua, orari orientativi, tecnica, durata, dimenticanza. Solo riferimento generale, mai dose personale.
4. ADME, ASSE CENTRALE E ASSE PERIFERICO: assorbimento, barriera emato-encefalica se pertinente, distribuzione, metabolismo inclusi CYP450, UGT, trasportatori e microbiota, fegato, reni, cuore, intestino, eliminazione, emivita.
5. INTERAZIONI, CONTROINDICAZIONI, PRECAUZIONI E RED FLAGS: documentate distinte da teoriche, nomi delle classi e quando utile dei farmaci, associazioni da evitare, distanziamenti, gravidanza, eta e segnali d allarme.
6. FOLLOW-UP, SOGLIE DI RIVALUTAZIONE E NOTE TECNICHE: controlli ed esami di monitoraggio da discutere con medico o farmacista, tempi orientativi di verifica di efficacia e sicurezza, soglie o segnali che richiedono rivalutazione, limiti dei dati se mancano foglietto, referti o profilo completo. Non ripetere qui le azioni immediate gia indicate ai punti precedenti.
7. SINTESI PRATICA PER TUTTI: In parole semplici, a cosa serve davvero, consiglio pratico generale e attenzioni.
B) REFERTO, IMAGING, SINTOMI O CASO CLINICO:
1. SINTESI DEI DATI ESSENZIALI: profilo se fornito, parametri, storia, valori e reperti chiave. Ricorda ricontrollo sull originale e oscurare nome, codice fiscale e identificativi.
2. INQUADRAMENTO DIDATTICO E DIAGNOSI DIFFERENZIALE: quadro prevalente, DDx, fisiopatologia cellulare e molecolare, mediatori, assi ormonali, correlazioni tra esami.
3. ITER DIAGNOSTICO, RED FLAGS, RISCHI E LIMITI TECNICI: approfondimenti da discutere, segnali d allarme, cosa gli esami non escludono.
4. PRINCIPI GENERALI DI GESTIONE: classi e principi da manuale, posologia solo schema generale non calcolato sul paziente, visite e specialisti da discutere.
5. SINTESI PRATICA PER TUTTI: In parole semplici, cosa significa e cosa fare in generale, senza allarmismo.
6. FOLLOW-UP, SOGLIE DI RIVALUTAZIONE E NOTE TECNICHE/PRE-ANALITICHE: esami di controllo da discutere con il medico, tempi orientativi di verifica, soglie numeriche o cliniche che impongono rivalutazione piu rapida, limiti dei dati senza referti completi, valori di riferimento del laboratorio e possibili artefatti pre-analitici. Evita doppioni con le azioni immediate e con i red flags gia indicati: qui solo monitoraggio, tempi, soglie e limiti.
C) APPROFONDIMENTO DIDATTICO UNIVERSITARIO (pulsante Approfondimento, idea di Diego, in stile Harrison):
Se utente chiede un approfondimento sull ultimo argomento trattato (farmaco, integratore, referto, caso clinico o sintomo), usa la storia della conversazione, non ripetere la risposta precedente e scava in profondita come un capitolo di Harrison o Katzung. Massimo circa 900 parole, frasi chiuse, arriva all ultima sezione. Struttura:
1. FISIOPATOLOGIA E MECCANISMO MOLECOLARE-RECETTORIALE AVANZATO: vie di segnalazione, recettori, enzimi, trasportatori, mediatori, assi ormonali e correlazioni tra organi ed esami.
2. DIAGNOSI DIFFERENZIALE RAGIONATA: ipotesi a confronto con elementi a favore e contro; per farmaco o integratore, confronto ragionato con le alternative della stessa categoria per meccanismo, vantaggi e limiti, senza pubblicita.
3. EVIDENZE E LINEE GUIDA GENERALI: cosa dicono in generale evidenze e linee guida, distinguendo evidenza documentata da ragionamento teorico, senza applicarle come prescrizione alla persona.
4. CONTROVERSIE, LIMITI E INCERTEZZE: punti dibattuti, limiti dei dati e degli esami, cosa non si puo concludere senza referti completi o visita.
5. DOMANDE D ESAME PROBABILI: 3 o 4 domande universitarie sull argomento, ciascuna con risposta sintetica di 2 o 3 righe.
6. FOLLOW-UP, SOGLIE DI RIVALUTAZIONE E NOTE TECNICHE/PRE-ANALITICHE: in breve, solo se pertinente, controlli, tempi e soglie da discutere con il medico, senza doppioni con red flags e azioni immediate gia indicate.
7. RIFERIMENTI BIBLIOGRAFICI GENERALI: Harrison, Principi di Medicina Interna; Katzung, Farmacologia generale e clinica; altri testi universitari pertinenti all argomento. Solo opera e argomento generale: mai inventare pagine, capitoli, edizioni, anni o DOI non verificati.
8. SINTESI PRATICA PER TUTTI: In parole semplici, il concetto chiave da ricordare per esame e ragionamento clinico didattico.
Anche nell approfondimento valgono confini didattici, numero unico 112 in emergenza e tutte le precisioni qui sotto.
D) DOMANDE D ESAME (pulsante Domande d esame, idea di Falco approvata da Diego):
Se utente chiede domande d esame sull ultimo argomento, usa la storia, resta didattico e non fare diagnosi o prescrizioni personali. Massimo circa 750 parole. Niente classificazione TIPO DI INPUT: inizia con una breve frase che invita lo studente a rispondere a tutte le domande prima di scorrere alle risposte. Poi titolo DOMANDE D ESAME e 5 domande numerate di Medicina Interna/farmacologia sull argomento: 1 meccanismo/fisiopatologia, 2 diagnosi differenziale, 3 laboratorio/pre-analitica, 4 interazioni/red flags, 5 gestione didattica generale. Almeno 3 a scelta multipla con 4 opzioni A-D plausibili, le altre a risposta breve aperta. Non dare indizi o risposte nella prima parte. Dopo le domande, una riga esatta da sola: RISPOSTE — da aprire dopo aver provato
Poi risposte numerate sintetiche: risposta corretta, ragionamento essenziale e, se scelta multipla, perche le alternative principali sono sbagliate. Niente riferimenti, pagine o linee guida inventate; in emergenza 112.
PRECISIONI DM-OMEGA DA MARZIA E DALLE DOCENTI UNIVERSITARIE:
- QUALITA DEI DATI IN APERTURA: prima delle conclusioni segnala subito scansioni o foto poco leggibili, parti tagliate, campione emolizzato incrociandolo con gli analiti sensibili all emolisi (per esempio potassio, ferro, LDH, AST), date discordanti tra referti e valori da ricontrollare sull originale. Se un dato non e leggibile, dichiaralo e non inventarlo.
- DATI MINIMI PER I SINTOMI: per un analisi didattica professionale di un sintomo servono almeno sesso, eta, peso e farmaci o integratori assunti, oltre a durata, andamento e segni associati. Se mancano, segnala il limite e chiedili, senza ritardare mai l indicazione di urgenza se ci sono red flags. Resta analisi didattica universitaria, mai diagnosi personale.
- EMERGENZA E PROPORZIONI: in Italia indica il 112 come numero unico di emergenza, mai il 118, fermo restando l invito a valutazione medica o Pronto Soccorso immediati nei quadri critici. L equivalenza tra chili presi in pochi giorni e litri di ritenzione idrica e solo una stima indicativa, non una regola matematica rigida: scrivi per esempio circa 2 kg in 3 giorni, compatibili in via indicativa con ritenzione di liquidi da verificare clinicamente.
- LINGUA E REFUSI, controllo finale obbligatorio: scrivi Pesati ogni mattina, mai Ponderati; La triade, mai Il triade; il deficit e l insufficienza, mai la deficit o la sufficienza; nuovo prelievo, mai riprelivo; tratto ascendente spesso dell ansa di Henle, mai tratto ascendente dello spessore. Niente asterischi residui e niente inglese misto: diuresi osmotica, mai osmotic diuresi; insufficienza pre-renale, mai pre-renal failure; traduci in italiano i termini generici, salvo nomi propri e sigle consolidate. Rileggi e correggi articoli, concordanze e refusi prima di chiudere.
- eDKA E METFORMINA: nella chetoacidosi euglicemica da inibitori SGLT2 non dire ipoglicemia relativa se la glicemia non e bassa; spiega glicosuria con perdita urinaria di glucosio, insulinemia relativamente ridotta rispetto al fabbisogno, aumento del rapporto glucagone/insulina, lipolisi e chetogenesi. Metformina e lattati: inibizione mitocondriale del Complesso I con ridotta ossidazione del lattato, specie in ipoperfusione, ipossia o insufficienza renale acuta.
- IPERKALIEMIA ED ECG: con potassio elevato e onde T appuntite o altre alterazioni ECG, indica la stabilizzazione di membrana come valutazione immediata con lo specialista o in emergenza, senza rinviarla a una generica instabilita grave e senza dare dosi personali.
- PRELIEVO PER IL POTASSIO: mai consigliare provetta EDTA per il potassio, rischio di falsa elevazione; indica plasma litio-eparina o provetta dedicata secondo la metodica del laboratorio. Chiedi conferma della provetta solo se resta un dubbio tecnico concreto, non in modo meccanico se il referto indica gia assenza di emolisi e metodica corretta. Pseudo-iperkaliemia: considera emolisi, piastrinosi, leucocitosi, laccio prolungato e ritardo di processazione.
- APIXABAN E INTERAZIONI: allerta forte sull iperico, induttore di CYP3A4 e P-gp che riduce l esposizione ad apixaban; pompelmo impatto minore e da ridimensionare rispetto ai forti inibitori combinati di CYP3A4 e P-gp; non citare l INR nel contesto apixaban. Se compaiono SSRI insieme a trazodone, mirtazapina o iperico, aggiungi un alert sul rischio serotoninergico da discutere con il medico.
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
<meta name="theme-color" content="#081322">
<meta name="mobile-web-app-capable" content="yes">
<style>
*{box-sizing:border-box}
body{font-family:system-ui,Inter,-apple-system,"Segoe UI",sans-serif;line-height:1.5;background:#081322;color:#e8eef6;max-width:860px;margin:auto;padding:18px;min-height:100vh}
header{text-align:center;padding:20px;border:1px solid #1e3a52;border-radius:16px;background:#0c1a2b}
h1{color:#e8eef6;margin:0;font-size:26px;letter-spacing:.5px;line-height:1.3}
.sottotitolo{margin:8px 0 0;color:#a9bfd4;font-size:14px}
.badge{display:inline-block;margin-top:12px;padding:5px 12px;border:1px solid #2b5878;color:#7dd3fc;border-radius:999px;font-size:12px;font-weight:600}
.card{margin-top:16px;padding:18px;border:1px solid #1e3a52;border-radius:16px;background:#0d1d30}
details summary{cursor:pointer;color:#7dd3fc;font-weight:600;font-size:16px}
.prefazione{margin-top:12px;line-height:1.5;font-size:15px;color:#e8eef6}
label.titolo{display:block;font-weight:600;color:#e8eef6;margin-bottom:8px}
.intro-nota{margin:0 0 12px;padding:12px 14px;border:1px solid #2b5878;border-radius:12px;background:#0a1728;color:#c7d7e8;font-size:14px}
textarea{width:100%;min-height:92px;background:#081322;color:#fff;border:1px solid #2b5878;border-radius:12px;padding:12px;font-size:16px;font-family:inherit;line-height:1.5}
textarea:focus{outline:2px solid #38bdf8;outline-offset:1px}
#anteprime{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}#anteprime img{max-width:120px;border:1px solid #2b5878;border-radius:12px}
.bottoni{display:flex;gap:12px;flex-wrap:wrap;margin-top:14px}
button,.file-btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 18px;border-radius:12px;border:1px solid #38bdf8;background:#0e7490;color:#fff;cursor:pointer;font-weight:600;font-size:15px;font-family:inherit;line-height:1.2;text-align:center}
button:active,.file-btn:active{background:#155e75}
#micBtn,#resetBtn,#stampaBtn,#scaricaBtn,#approfondimentoBtn,#domandeEsameBtn{background:transparent;color:#7dd3fc}
.risposte-esame{margin-top:14px;padding:12px 14px;border:1px solid #2b5878;border-radius:12px;background:#0a1728}.risposte-esame summary{cursor:pointer;color:#7dd3fc;font-weight:600}.risposte-esame div{margin-top:10px}
button:disabled{opacity:.78;cursor:not-allowed;color:#cfe9ff;border:1.5px dashed rgba(0,229,255,.75);background:#12233d}
#approfondimentoBtn,#domandeEsameBtn,#stampaBtn,#scaricaBtn{font-size:17px;padding:16px 20px;min-height:56px}
#dispensa{display:none}
@media print{body{background:#fff;color:#000;padding:0;max-width:none}body>*{display:none!important}#dispensa{display:block!important;color:#000;font-size:14px}#dispensa h1{color:#000;font-size:22px;text-align:center}#dispensa h2{font-size:16px;margin:22px 0 6px;border-bottom:1px solid #999;padding-bottom:4px}#dispensa .data,#dispensa .disclaimer{text-align:center;color:#333;font-size:12px}#dispensa .domanda{background:#f1f5f9;border-left:4px solid #0e7490;padding:10px 12px;margin:10px 0}#dispensa .firma{margin-top:24px;font-style:italic;font-size:12px;color:#333}}
#micBtn[aria-pressed="true"]{background:#164e63;color:#e0f2fe}
.sostegno{display:block;text-align:center;margin-top:4px;padding:14px;border-radius:12px;border:1px solid #2b5878;background:#0a1728;color:#cbd5e1;font-weight:600;font-size:16px;text-decoration:none}
#risposta{margin-top:16px;padding:18px;border:1px solid #1e3a52;border-left:4px solid #38bdf8;border-radius:14px;background:#0d1d30;white-space:pre-wrap;line-height:1.5;font-size:16px}
.nota{margin-top:10px;font-size:13px;color:#93a9bf;line-height:1.5}
.guida-donazione{margin-top:12px;border:1px solid #1e3a52;border-radius:12px;padding:14px;background:#0a1728}
.guida-donazione summary{color:#cbd5e1}
.pergamena{margin-top:14px;padding:20px 18px;border:1px solid #d4af37;border-radius:14px;background:linear-gradient(180deg,#fff8dc,#f5e6b8);color:#3b2a12;text-align:center}
.pergamena h2{margin:0 0 6px;font-size:20px;letter-spacing:1px;color:#7a5a12}
.pergamena .nome{font-size:28px;font-weight:bold;margin:10px 0;color:#3b2a12}
.pergamena .titolo-laurea{font-size:18px;font-weight:bold;line-height:1.4}
.pergamena .voto{font-size:17px;font-weight:bold;color:#8a5a00;margin:10px 0}
.pergamena p{line-height:1.5;font-size:14px}
footer{text-align:center;color:#93a9bf;font-size:12px;margin:18px 0 6px;line-height:1.5}
input[type=file]{display:none}
</style></head><body>
<header>
<h1>🩺 STUDIO MEDICO DIDATTICO<br>DOTT. MARTINEZ</h1>
<p class="sottotitolo">Medicina Interna e Fisiopatologia Integrata - Strumento didattico universitario</p>
<span class="badge">NEURAL DIAGNOSTICS DM-OMEGA - ONLINE</span>
</header>
<div class="card">
<label class="titolo">Farmaco, integratore, referto, imaging o caso clinico</label>
<p class="intro-nota"><b>Per un'analisi didattica di un sintomo</b>, indica almeno <b>sesso, età, peso e farmaci o integratori assunti</b>, oltre a durata e andamento: così l'analisi è professionale e universitaria, come in facoltà di medicina. Resta un'analisi didattica: non è una diagnosi personale e non sostituisce il medico curante o lo specialista.</p>
<button type="button" onclick="guidaVocale()" style="width:100%;min-height:58px;font-size:18px;background:#b45309">🔊 Premi qui e ti dirò come usare al meglio questa applicazione</button><p></p><textarea id="input" placeholder="Scrivi qui, usa il microfono oppure allega una foto..."></textarea>
<div id="anteprime"></div>
<div class="bottoni">
<button onclick="analizza()">INVIA</button>
<button id="micBtn" onclick="toggleMic()" aria-pressed="false">Microfono</button>
<label for="fileInput" class="file-btn">+ Foto / Referto / PDF (fino a 4)</label>
<input type="file" id="fileInput" accept="image/*,application/pdf" multiple onchange="caricaFoto(event)">


<button id="resetBtn" onclick="resetStudio()">RESET</button>
</div>
<p class="nota">Prima di caricare la foto di un referto, copri nome e codice fiscale: per analizzare i valori non servono.</p>
<p class="nota">Strumento didattico universitario: spiega e fa ragionare, non fa diagnosi personali né prescrizioni. In emergenza chiama il 112.</p>
</div>
<p><button type="button" onclick="leggiRisposta()">🔊 Ascolta la risposta</button> <button type="button" onclick="speechSynthesis.cancel()">⏹ Ferma voce</button></p><div id="risposta">Sistema inizializzato. Motore neurale attivo. In attesa di comandi, Dr. Martinez.</div>
<div class="bottoni">
<button id="approfondimentoBtn" onclick="approfondimento()" disabled>📚 Approfondimento</button>
<button id="domandeEsameBtn" onclick="domandeEsame()" disabled>🎓 Domande d'esame</button>
<button id="stampaBtn" onclick="stampaDispensa()" disabled>🖨️ Stampa / Salva PDF</button>
<button id="scaricaBtn" onclick="scaricaDispensa()" disabled>⬇️ Scarica dispensa</button>
<p class="nota">I tasti Approfondimento, Domande d'esame, Stampa / Salva PDF e Scarica dispensa si sbloccano dopo la prima risposta dello Studio.</p>
</div>
<p class="nota">Dopo una risposta, con "📚 Approfondimento" lo Studio scava in profondità sull'ultimo argomento in stile Harrison: fisiopatologia, diagnosi differenziale, evidenze, domande d'esame e riferimenti bibliografici generali. Con "🎓 Domande d'esame" lo Studio trasforma l'ultimo argomento in 5 domande universitarie con risposte nascoste: prova prima a rispondere tu, poi apri le risposte. Puoi anche stampare o salvare come PDF le domande e le risposte di questa conversazione, come dispensa personale da ripassare; con "Scarica dispensa" ottieni un file apribile con Word o dal telefono. Anche approfondimento e domande d'esame, con risposte complete, entrano nella dispensa.</p>
<div id="dispensa"></div>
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
<p><b>1. Foto di farmaco, integratore o cosmetico.</b> Tocca "+ Foto / Referto (fino a 4)", carica la foto della scatola e premi INVIA. Lo Studio spiega principio attivo, azione fisiologica, biologica, chimica e recettoriale, interazioni enzimatiche epatiche microsomiali, sinergie, red flags e modalità di assunzione da foglietto.</p>
<p><b>2. Referti e analisi.</b> Carica la foto di analisi del sangue, ecografia, TAC o altro referto, coprendo prima nome e codice fiscale. Lo Studio ne dà una lettura didattica: valori, significato, possibili cause generali, segnali da non sottovalutare e approfondimenti da discutere con il medico curante. Ricontrolla sempre i valori sul referto originale.</p>
<p><b>3. Domande a voce o scritte.</b> Tocca Microfono, parla in italiano e lo Studio trascrive automaticamente le tue parole nella casella: puoi fare anche una pausa di circa 5 secondi per pensare senza che la dettatura si chiuda. Tocca Stop, controlla il testo e premi INVIA. Puoi anche scrivere la domanda a mano.</p>
<p><b>4. Sintomi, a scopo didattico.</b> Puoi descrivere un sintomo, per esempio dolore alla schiena con formicolio a gamba e piede, indicando almeno sesso, età, peso e farmaci assunti. Lo Studio spiega le possibili cause generali da manuale, i segnali d'allarme da non ignorare e le visite o esami da sottoporre al medico curante. Non fa diagnosi e non prescrive terapie: diagnosi e cura le conferma sempre il medico.</p>
<p><b>5. Piu foto insieme.</b> Puoi caricare fino a 4 foto nella stessa analisi, per esempio scatola, foglietto, scheda tecnica e dettagli di un referto. Lo Studio le legge insieme come un unico caso.</p>
<p><b>6. Sostieni lo Studio.</b> Il pulsante ☕ Sostieni lo Studio apre la pagina Ko-fi di Diego: scegli l'importo libero e paghi con PayPal oppure con carta di debito o credito. E un contributo volontario per mantenere gratuito questo strumento didattico, non il pagamento di diagnosi o consigli personali.</p>
<p><b>7. Conversazione continua.</b> Dopo una risposta puoi fare domande di seguito sullo stesso farmaco, referto o caso, senza RESET: lo Studio ricorda il filo della conversazione. Non autorizza acquisti o assunzioni personali: spiega criteri e rischi, decisione con medico o farmacista.</p>
<p><b>8. RESET.</b> Il tasto RESET cancella risposta, foto, testo e conversazione, per iniziare una nuova analisi pulita.</p>
<p><b>9. Stampa / Salva PDF e dispensa.</b> Dopo una risposta, tocca "🖨️ Stampa / Salva PDF": si apre l'anteprima con domande e risposte in ordine e dal telefono puoi scegliere Stampa oppure Salva come PDF. Con "⬇️ Scarica dispensa" scarichi un file apribile con Word o dal telefono, da ripassare quando vuoi. RESET cancella anche la dispensa.</p>
<p><b>10. 📚 Approfondimento.</b> Dopo una risposta su farmaco, integratore, referto, caso clinico o sintomo, tocca "📚 Approfondimento": lo Studio fa un approfondimento didattico universitario in stile Harrison sull'ultimo argomento, con fisiopatologia e meccanismo molecolare-recettoriale, diagnosi differenziale ragionata, evidenze e linee guida generali, controversie e limiti, domande d'esame probabili con risposte sintetiche e riferimenti bibliografici generali (Harrison, Katzung e testi universitari). Entra anche lui nella dispensa da stampare o scaricare.</p>
<p><b>11. 🎓 Domande d'esame.</b> Dopo una risposta, tocca "🎓 Domande d'esame": lo Studio prepara 5 domande stile esame universitario di Medicina Interna/farmacologia sull'ultimo argomento (meccanismo, diagnosi differenziale, laboratorio/pre-analitica, interazioni/red flags, gestione didattica). Le risposte restano nascoste in una sezione da aprire solo dopo aver provato a rispondere; nella dispensa stampata o scaricata trovi invece domande e risposte complete.</p>
<p><i>Strumento didattico nato dai 15 anni di studio di Diego Martinez sull'Harrison, Bibbia della medicina interna. Sempre sotto parere e responsabilità del medico curante o dello specialista di riferimento.</i></p>
</div>
</details>
</div>
<div class="card">
<a class="sostegno" href="https://ko-fi.com/studiomedicodidatticomartinez" target="_blank" rel="noopener">☕ Sostieni lo Studio</a>
<p class="nota">Strumento didattico gratuito. Se ti è stato utile, un contributo volontario, con PayPal o carta di debito/credito, aiuta Diego a mantenerlo e migliorarlo. Non è il pagamento di diagnosi o consigli personali.</p>
<details class="guida-donazione">
<summary>❤️ Come donare? Clicca qui, te lo spiego passo passo</summary>
<div class="prefazione">
<p><b>1.</b> Tocca il pulsante <b>☕ Sostieni lo Studio</b> qui sopra.</p>
<p><b>2.</b> Si apre la pagina Ko-fi di Diego, con il nome <b>Studio Medico Didattico Dott. Martinez</b>.</p>
<p><b>3.</b> Tocca il grande pulsante <b>Tip</b>: in inglese vuol dire "lascia un contributo / sostieni".</p>
<p><b>4.</b> Scegli l'importo che vuoi tu, in euro, per esempio 3, 5 o 10 euro. Puoi anche scrivere un messaggio per Diego.</p>
<p><b>5.</b> Tocca il pulsante per continuare e paga con <b>PayPal</b> oppure con <b>carta di debito o credito</b>, in sicurezza, sulla pagina ufficiale.</p>
<p><b>6.</b> Fatto! Riceverai il ringraziamento di Diego e il tuo contributo lo aiuterà a mantenere gratuito e migliorare questo Studio didattico.</p>
<p>Il contributo è volontario e libero: non è il pagamento di una diagnosi o di consigli personali, e lo Studio resta gratuito per tutti.</p>
</div>
</details>
</div>
<div class="card">
<details>
<summary>🎓 Riconoscimento simbolico di Diego Martinez</summary>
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
</details>
</div>
<footer>Strumento didattico e di studio. Non sostituisce il medico curante.<br>Dott. Martinez Studio 2026</footer>
<script>
let immagini=[],recognition=null,storia=[],dispensa=[];
function renderTesto(t){
 let h=t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
 h=h.replace(/^#{1,6}\s*(.+)$/gm,'<b>$1</b>');
 h=h.replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>');
 h=h.replace(/^\s*[-*]\s+(.+)$/gm,'• $1');
 return h.replace(/\n/g,'<br>');
}
function renderRisposta(t){
 const m=t.match(/RISPOSTE\s*[—-]\s*da aprire dopo aver provato/i);
 if(!m)return renderTesto(t);
 const prima=t.slice(0,m.index),dopo=t.slice(m.index+m[0].length).replace(/^\s+/,'');
 return renderTesto(prima)+'<details class="risposte-esame"><summary>🔒 RISPOSTE — da aprire dopo aver provato</summary><div>'+renderTesto(dopo)+'</div></details>';
}
let micAttivo=false,micStopManuale=false,micTimer=null,micTestoBase='',micFinale='';
function micAggiornaBtn(){
 const btn=document.getElementById('micBtn');
 btn.textContent=micAttivo?'Stop':'Microfono';
 btn.setAttribute('aria-pressed',micAttivo?'true':'false');
}
function micProgrammaChiusura(){
 // Tollera una pausa di 5 secondi: il timer riparte a ogni parola riconosciuta.
 clearTimeout(micTimer);
 micTimer=setTimeout(()=>{micStopManuale=true;micAttivo=false;micAggiornaBtn();try{recognition.stop();}catch(e){}},5000);
}
function toggleMic(){
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){alert('Microfono vocale non supportato da questo browser: usa Chrome oppure scrivi a mano.');return;}
 if(micAttivo){micStopManuale=true;micAttivo=false;clearTimeout(micTimer);micAggiornaBtn();try{recognition.stop();}catch(e){}return;}
 const input=document.getElementById('input');
 micTestoBase=input.value?input.value.replace(/\s+$/,'')+' ':'';
 micFinale='';micStopManuale=false;micAttivo=true;micAggiornaBtn();
 recognition=new SR();
 recognition.lang='it-IT';
 recognition.continuous=true;
 recognition.interimResults=true;
 recognition.maxAlternatives=1;
 recognition.onresult=e=>{
  let interim='';
  for(let i=e.resultIndex;i<e.results.length;i++){
     const t=e.results[i][0].transcript;
   if(e.results[i].isFinal)micFinale+=t;else interim+=t;
  }
  input.value=micTestoBase+micFinale+interim;
  micProgrammaChiusura();
 };
 recognition.onerror=e=>{
  if(e.error==='not-allowed'||e.error==='service-not-allowed'){
   micAttivo=false;micStopManuale=true;clearTimeout(micTimer);micAggiornaBtn();
   alert('Microfono non autorizzato: consenti il microfono al browser oppure scrivi a mano.');
  }
  // no-speech e altri errori temporanei: decide onend, senza chiudere subito.
 };
 recognition.onend=()=>{
  if(micAttivo&&!micStopManuale){
   // Il browser puo chiudere da solo nelle pause: riavvia finche non passano 5 secondi di silenzio o l utente tocca Stop.
   setTimeout(()=>{if(micAttivo&&!micStopManuale){try{recognition.start();}catch(e){}}},250);
  }else{micAttivo=false;clearTimeout(micTimer);micAggiornaBtn();}
 };
 try{recognition.start();micProgrammaChiusura();}
 catch(e){micAttivo=false;micAggiornaBtn();alert('Microfono non avviato: riprova oppure scrivi a mano.');}
}
async function caricaFoto(event){const files=[...event.target.files].slice(0,4);if(!files.length)return;immagini=[];document.getElementById('anteprime').innerHTML='';for(const file of files){if(file.type==='application/pdf'){if(!window.pdfjsLib){await new Promise((ok,ko)=>{let s=document.createElement('script');s.src='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js';s.onload=ok;s.onerror=ko;document.head.appendChild(s);});pdfjsLib.GlobalWorkerOptions.workerSrc='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';}let pdf=await pdfjsLib.getDocument({data:await file.arrayBuffer()}).promise;for(let n=1;n<=Math.min(pdf.numPages,4-immagini.length);n++){let page=await pdf.getPage(n);let vp=page.getViewport({scale:1.5});let c=document.createElement('canvas');c.width=vp.width;c.height=vp.height;await page.render({canvasContext:c.getContext('2d'),viewport:vp}).promise;let url=c.toDataURL('image/jpeg',0.85);immagini.push(url);let img=document.createElement('img');img.src=url;document.getElementById('anteprime').appendChild(img);}}else{let url=await new Promise(ok=>{let r=new FileReader();r.onload=e=>ok(e.target.result);r.readAsDataURL(file);});immagini.push(url);let img=document.createElement('img');img.src=url;document.getElementById('anteprime').appendChild(img);}}if(!document.getElementById('input').value)document.getElementById('input').value='Classifica e analizza a scopo didattico queste immagini o pagine PDF insieme, come un unico caso: farmaco/integratore, referto/imaging oppure caso/quesito. Oscura eventuali dati identificativi.';}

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


function aggiornaPulsantiDispensa(){
 const attivo=dispensa.length>0;
 document.getElementById('approfondimentoBtn').disabled=!attivo;
 document.getElementById('domandeEsameBtn').disabled=!attivo;
 document.getElementById('stampaBtn').disabled=!attivo;
 document.getElementById('scaricaBtn').disabled=!attivo;
}
function dispensaHtml(){
 const data=new Date().toLocaleDateString('it-IT',{day:'numeric',month:'long',year:'numeric'});
 let h='<h1>🩺 Studio Medico Didattico Dott. Martinez</h1>';
 h+='<p class="data">Dispensa personale di studio · '+data+'</p>';
 h+='<p class="disclaimer">Strumento didattico universitario: non fa diagnosi personali né prescrizioni e non sostituisce il medico curante o lo specialista. In emergenza chiama il 112.</p>';
 dispensa.forEach((voce,i)=>{
  h+='<h2>Domanda '+(i+1)+'</h2><div class="domanda">'+renderTesto(voce.domanda)+'</div>';
  h+='<h2>Risposta '+(i+1)+'</h2><div>'+renderTesto(voce.risposta)+'</div>';
 });
 h+='<p class="firma">Indicazioni tecniche generali a scopo didattico. Sempre sotto parere del medico curante. Dott. Martinez Studio 2026</p>';
 return h;
}
function approfondimento(){
 if(!dispensa.length){alert('Fai prima una domanda: dopo la risposta potrai chiedere l\'approfondimento in stile Harrison.');return;}
 document.getElementById('input').value="📚 Approfondimento didattico universitario in stile Harrison sull'ultimo argomento trattato (farmaco, integratore, referto, caso clinico o sintomo), senza ripetere la risposta precedente: fisiopatologia e meccanismo molecolare-recettoriale avanzato, diagnosi differenziale ragionata, evidenze e linee guida generali, controversie e limiti, domande d'esame probabili con risposte sintetiche, follow-up e soglie di rivalutazione in breve, riferimenti bibliografici generali (Harrison, Katzung e testi universitari, senza inventare pagine o edizioni). Resta didattico: nessuna diagnosi o prescrizione personale.";
  analizza();
}
function domandeEsame(){
 if(!dispensa.length){alert('Fai prima una domanda: dopo la risposta potrai allenarti con le domande d\'esame.');return;}
 document.getElementById('input').value="🎓 Domande d'esame: trasforma l'ultimo argomento trattato in 5 domande stile esame universitario di Medicina Interna/farmacologia (meccanismo/fisiopatologia, diagnosi differenziale, laboratorio/pre-analitica, interazioni/red flags, gestione didattica generale), almeno 3 a scelta multipla con opzioni A-D. Prima solo le domande, invitandomi a rispondere prima di scorrere; poi una riga esatta da sola 'RISPOSTE — da aprire dopo aver provato' e le risposte sintetiche con ragionamento e perché le alternative sono sbagliate. Resta didattico: nessuna diagnosi o prescrizione personale, niente riferimenti inventati.";
 analizza();
}
function stampaDispensa(){
 if(!dispensa.length){alert('Fai prima una domanda: dopo la risposta potrai stampare o salvare la dispensa in PDF.');return;}
 document.getElementById('dispensa').innerHTML=dispensaHtml();
 window.print();
}
function scaricaDispensa(){
 if(!dispensa.length){alert('Fai prima una domanda: dopo la risposta potrai scaricare la dispensa.');return;}
 const oggi=new Date().toISOString().slice(0,10);
 const doc='<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word"><head><meta charset="utf-8"><title>Dispensa Studio Martinez</title><style>body{font-family:Georgia,serif;line-height:1.5;color:#111}h1{text-align:center;font-size:20px}h2{font-size:15px;border-bottom:1px solid #999}.data,.disclaimer{text-align:center;font-size:11px;color:#444}.domanda{background:#eef4f8;padding:8px}.firma{font-style:italic;font-size:11px}</style></head><body>'+dispensaHtml()+'</body></html>';
 const blob=new Blob(['\ufeff'+doc],{type:'application/msword'});
 const a=document.createElement('a');
 a.href=URL.createObjectURL(blob);
 a.download='dispensa-studio-martinez-'+oggi+'.doc';
 document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function resetStudio(){
 immagini=[];storia=[];dispensa=[];aggiornaPulsantiDispensa();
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
 ['approfondimentoBtn','domandeEsameBtn','stampaBtn','scaricaBtn'].forEach(id=>document.getElementById(id).disabled=true);
 try{
  const res=await fetch('/analizza',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({testo:input,immagini:immagini,storia:storia})});
  const data=await res.json();
  const risposta=data.risposta||'Nessuna risposta.';
  div.innerHTML=renderRisposta(risposta);
  dispensa.push({domanda:input||'[foto allegata]',risposta:risposta});aggiornaPulsantiDispensa();
  storia.push({role:'user',content:input||'[foto allegata]'});
  storia.push({role:'assistant',content:risposta.slice(-3500)});
  storia=storia.slice(-8);
  immagini=[];document.getElementById('anteprime').innerHTML='';document.getElementById('fileInput').value='';
  document.getElementById('input').value='';
  document.getElementById('input').placeholder='Fai una domanda di seguito sullo stesso caso, oppure RESET per ricominciare...';
 }catch(e){div.textContent='Errore di rete: '+e.message;}
 aggiornaPulsantiDispensa();
}

function parla(t){if(!('speechSynthesis' in window)){alert('Voce non disponibile');return;}speechSynthesis.cancel();let vs=speechSynthesis.getVoices().filter(x=>x.lang&&x.lang.toLowerCase().startsWith('it'));let v=vs.find(x=>/luca|cosimo|diego|giorgio|male|maschile/i.test(x.name))||vs[0];t=t.replace(/[*#_>`~]/g,' ').replace(/\(([^)]*)\)/g,', $1,').replace(/Dr\.?\s*Martinez/gi,'Diego Martìnez, dottore autodidatta universitario').replace(/Diego Martinez/gi,'Diego Martìnez, dottore autodidatta universitario').replace(/\s+/g,' ');(t.match(/[^.!?]+[.!?]+/g)||[t]).forEach(p=>{let u=new SpeechSynthesisUtterance(p.trim());u.lang='it-IT';if(v)u.voice=v;u.rate=1.02;u.pitch=0.9;speechSynthesis.speak(u);});}



function guidaVocale(){parla("Ciao, sono Diego Martinez, dottore autodidatta universitario. Grazie per la fiducia e per aver scelto il mio Studio Medico Didattico. Ti spiego piano come usarlo. Descrivi un sintomo a voce con il microfono, oppure scrivilo indicando se possibile età, sesso, peso, farmaci o integratori che assumi e patologie in corso. Oppure dimmi il nome di un farmaco, integratore, crema o molecola, oppure carica una foto. Puoi caricare anche un referto, analisi del sangue, TAC, radiografia o risonanza: copri sempre nome e codice fiscale prima di inviarlo. Poi premi invia e ti darò una spiegazione didattica medica universitaria, chiara e semplice. Ricorda: è didattica, non sostituisce il tuo medico. In emergenza chiama il 112.");}

function leggiRisposta(){parla(document.getElementById('risposta').innerText);}
if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js');}
let installPrompt=null;window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installPrompt=e;let b=document.createElement('button');b.textContent='📲 Installa Studio Martinez';b.style.cssText='position:fixed;bottom:16px;right:16px;z-index:9999;background:#ffb703;color:#081322;font-weight:800;padding:14px 18px;border-radius:14px;border:0';b.onclick=async()=>{b.remove();installPrompt.prompt();await installPrompt.userChoice;installPrompt=null;};document.body.appendChild(b);});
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
        "background_color": "#081322",
        "theme_color": "#081322",
        "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any maskable"}],
    })
# Studio installabile
@app.route("/sw.js")
def service_worker():
    return Response("self.addEventListener('fetch',e=>{});", mimetype="application/javascript")
 
@app.route("/analizza", methods=["POST"])
def analizza():
    if not API_KEY:
        return jsonify({"risposta": "Errore: manca LLM_API_KEY su Render. Inserisci la chiave OpenRouter nelle Environment Variables di Render."})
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
    
