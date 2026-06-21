from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

from textblob import TextBlob

def analyze_sentiment_local(text):
    
    text = text.lower()
    positivas = ["bueno", "rico", "excelente", "delicioso", "sabroso", "genial", "me encanta", "buena", "bien"]
    negativas = ["malo", "feo", "horrible", "pesimo", "asqueroso", "no me gusta", "mala", "mal", "fria"]
    
    score = 0
    for p in positivas:
        if p in text:
            score += 1
    for n in negativas:
        if n in text:
            score -= 1
            
    if score > 0:
        return "Positivo"
    elif score < 0:
        return "Negativo"
    else:
        return "Neutral"

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    if not data or 'text' not in data:
        return jsonify({"error": "No se proporciono el campo 'text'"}), 400
    
    text = data['text']
    
    sentiment = analyze_sentiment_local(text)
    
    return jsonify({
        "service": "Local Model (Exam)",
        "sentiment": sentiment,
        "text": text
    })

if __name__ == '__main__':
    print("Iniciando Servicio Local de Sentimientos en puerto 5001...")
    app.run(debug=True, port=5001)
