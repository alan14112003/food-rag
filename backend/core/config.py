import os
from dotenv import load_dotenv

# Load .env from backend directory
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))

class Config:
    # Paths - BACKEND_DIR points to backend/, BASE_DIR points to project root
    BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    BASE_DIR = os.path.dirname(BACKEND_DIR)
    DATA_PATH = os.path.join(BASE_DIR, "cleaned_food_recipes.csv")
    INDEX_DIR = os.path.join(BACKEND_DIR, "embeddings")
    FAISS_INDEX_PATH = os.path.join(INDEX_DIR, "recipe_index.faiss")
    METADATA_PATH = os.path.join(INDEX_DIR, "metadata.pkl")
    
    # Model
    MODEL_NAME = 'all-MiniLM-L6-v2'
    
    # LLM
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    LLM_MODEL_NAME = "gemini-3.5-flash-lite"
    
    # MongoDB Config
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    MONGO_DB_NAME = "food_rag_db"
    MONGO_COLLECTION_NAME = "recipes"
    
    # Search
    TOP_K = 10
    SIMILARITY_THRESHOLD = 0.3

    # Auth
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-it")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
