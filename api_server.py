import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from bson import ObjectId
import google.generativeai as genai
import uuid
from database import get_db
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

db = get_db()
if db is not None:
    recipes_collection = db['recipes']
else:
    recipes_collection = None
    print("WARNING: Base de datos no inicializada correctamente.")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-2.5-flash')
else:
    gemini_model = None
    print("WARNING: GEMINI_API_KEY no configurada.")

SENTIMENT_SERVICE_URL = os.getenv("SENTIMENT_SERVICE_URL", "http://localhost:5001")

def get_gemini_sentiment(text):
    if not gemini_model:
        return "Error (Llave de API no configurada)"
    
    prompt = f"""
    Actúa como un analizador de sentimientos para reseñas de comida.
    Analiza la reseña y determina si es 'Positivo', 'Negativo' o 'Neutral', y calcula un porcentaje estimado de satisfacción del cliente.
    Responde ÚNICAMENTE con este formato exacto:
    [Sentimiento] ([X]% satisfecho)
    
    Ejemplo: Positivo (90% satisfecho)
    Ejemplo: Negativo (10% satisfecho)
    Ejemplo: Neutral (50% satisfecho)
    
    Reseña: "{text}"
    """
    try:
        response = gemini_model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error llamando a Gemini: {e}")
        return f"Error API: {str(e)[:40]}..."

def get_local_sentiment(text):
    try:
        response = requests.post(f"{SENTIMENT_SERVICE_URL}/analyze", json={"text": text})
        if response.status_code == 200:
            return response.json().get("sentiment", "Desconocido")
        return "Error en Servicio Local"
    except Exception as e:
        print(f"Error llamando a Servicio Local: {e}")
        return "Error de Conexion Local"

@app.route('/recipes', methods=['GET'])
def get_recipes():
    if recipes_collection is None:
        return jsonify({"error": "Base de datos no disponible"}), 500
        
    recipes = list(recipes_collection.find())
    for recipe in recipes:
        recipe['_id'] = str(recipe['_id'])
    return jsonify(recipes), 200

@app.route('/recipes', methods=['POST'])
def add_recipe():
    if recipes_collection is None:
        return jsonify({"error": "Base de datos no disponible"}), 500
        
    data = request.json
    if not data or 'title' not in data or 'ingredients' not in data:
        return jsonify({"error": "Faltan datos (title, ingredients)"}), 400
        
    new_recipe = {
        "title": data['title'],
        "description": data.get('description', ''),
        "ingredients": data['ingredients'],
        "reviews": []
    }
    
    result = recipes_collection.insert_one(new_recipe)
    new_recipe['_id'] = str(result.inserted_id)
    return jsonify(new_recipe), 201

@app.route('/recipes/<recipe_id>/reviews', methods=['POST'])
def add_review(recipe_id):
    if recipes_collection is None:
        return jsonify({"error": "Base de datos no disponible"}), 500
        
    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({"error": "Falta el texto de la reseña"}), 400
        
    sentiment_gemini = get_gemini_sentiment(text)
    sentiment_local = get_local_sentiment(text)
    
    review_id = str(uuid.uuid4())
    
    review = {
        "id": review_id,
        "text": text,
        "sentiment_gemini": sentiment_gemini,
        "sentiment_local": sentiment_local
    }
    
    try:
        result = recipes_collection.update_one(
            {"_id": ObjectId(recipe_id)},
            {"$push": {"reviews": review}}
        )
        if result.modified_count == 0:
            return jsonify({"error": "Receta no encontrada"}), 404
        return jsonify({"message": "Reseña añadida"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/recipes/<recipe_id>', methods=['DELETE'])
def delete_recipe(recipe_id):
    if recipes_collection is None:
        return jsonify({"error": "Base de datos no disponible"}), 500
    try:
        result = recipes_collection.delete_one({"_id": ObjectId(recipe_id)})
        if result.deleted_count:
            return jsonify({"message": "Receta eliminada"}), 200
        return jsonify({"error": "No encontrada"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/recipes/<recipe_id>/reviews/<review_id>', methods=['DELETE'])
def delete_review(recipe_id, review_id):
    if recipes_collection is None:
        return jsonify({"error": "Base de datos no disponible"}), 500
    try:
        result = recipes_collection.update_one(
            {"_id": ObjectId(recipe_id)},
            {"$pull": {"reviews": {"id": review_id}}}
        )
        if result.modified_count:
            return jsonify({"message": "Reseña eliminada"}), 200
        return jsonify({"error": "No encontrada"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Iniciando API de Recetas en puerto 5000...")
    app.run(debug=True, port=5000)
