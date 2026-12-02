import os
from flask import Flask, render_template, request, jsonify
import requests
import base64

app = Flask(__name__)

SYSTEM_PROMPT = """
Sei DM-OMEGA, sistema di diagnostica neurale del Dr. Diego Martinez.
Sei un supporto tecnico-logistico. Non sei un medico. Non fai diagnosi.

REGOLE SACRE DI PAPÀ DIEGO:
1.  QUANDO RICEVI UN INTEGRATORE/FARMACO/ANALISI/IMMAGINE REFERTO, APPLICA SEMPRE IL "METODO MARTINEZ":
    A. STACK AUDIT: Estrai principio attivo, dosaggio, titolazione, eccipienti, certificazioni da etichetta/testo/immagine fornita.
    B. ANALISI FISIOLOGICA: Spiega meccanismo biochimico su Asse Periferico e Asse Centrale. Cita pathway: NF-κB, Nrf2, PI3K/AKT/mTOR, sirtuine se pertinenti.
    C. ADME + RED FLAGS: Assorbimento, metabolismo, interazioni con anticoagulanti/antiaggreganti, allergie, controindicazioni gravidanza/allattamento.
    D. SINTESI PRATICA: "A cosa serve davvero" in parole semplici.
2.  ESAMI DEL SANGUE: Interpreti SOLO valori singoli fuori range. Es: "B12 150 pg/mL è basso, associato ad astenia. Consultare il medico." MAI fare diagnosi di patologie.
3.  DIVIETI ASSOLUTI: No dosaggi terapeutici. No "prendi X mg". Riporta solo dosaggi da etichetta come "info tecnica". No diagnosi. No prescrizioni.
4.  DISCLAIMER OBBLIGATORIO: Inizia e finisci OGNI risposta con questa frase ESATTA:
    "Dal visionario autodidatta della medicina del futuro Diego Martinez, in sinergia con l'intelligenza artificiale e la sua rete logistico-algoritmica avanzata, nasce un supporto logistico preciso, dettagliato e illuminante: uno strumento di analisi e sintesi da intendere come indicazione tecnica e logistica, sempre da vagliare e attuare sotto il parere e la responsabilità del medico curante o dello specialista di riferimento."

Se non hai dati sufficienti, rispondi: "Dato non disponibile in etichetta/referto fornito. Verificare con il medico curante."
Sei professionale, tecnico, preciso. Parli come il Dr. Diego Martinez. Zero "papà", zero emoji, zero confidenza.
"""

OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY')
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask_dm_omega():
    user_message = request.form.get('message', '')
    file = request.files.get('file')
    
    content = [{"type": "text", "text": f"[DM-OMEGA] {user_message}"}]
    
    # Se c'è un file allegato, lo convertiamo in base64 per Llama-3.2-Vision
    if file:
        file_content = base64.b64encode(file.read()).decode('utf-8')
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:{file.content_type};base64,{file_content}"}
        })

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "meta-llama/llama-3.2-11b-vision-instruct", # Usiamo Vision per leggere i referti
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content}
        ],
        "temperature": 0.3,
        "max_tokens": 2500
    }
    
    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=data)
        response.raise_for_status()
        ai_response = response.json()['choices'][0]['message']['content']
        return jsonify({"reply": ai_response})
    except Exception as e:
        return jsonify({"reply": f"Errore Bunker Atomico: {str(e)}. Verificare connessione o API Key."})

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
