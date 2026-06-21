import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "recipes_db")

def get_db():
    try:
        client = MongoClient(MONGO_URI)
        client.admin.command('ping')
        db = client[MONGO_DB_NAME]
        return db
    except Exception as e:
        print(f"Error al conectar a MongoDB: {e}")
        return None

def init_db():
    db = get_db()
    if db is not None:
        print(f"Conectado a la base de datos: {MONGO_DB_NAME}")
    return db
