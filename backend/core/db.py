import pymongo
from pymongo.collection import Collection
from pymongo.database import Database
from typing import Optional
from .config import Config

class MongoDB:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoDB, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self.client: Optional[pymongo.MongoClient] = None
        self.db: Optional[Database] = None
        self._initialized = True
        
    def connect(self):
        """Establish connection to MongoDB."""
        if self.client is None:
            try:
                print(f"🔌 Connecting to MongoDB at {Config.MONGO_URI}...")
                self.client = pymongo.MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
                # Force connection check
                self.client.server_info()
                self.db = self.client[Config.MONGO_DB_NAME]
                print("✅ Connected to MongoDB successfully.")
            except Exception as e:
                print(f"❌ Failed to connect to MongoDB: {e}")
                raise e
                
    def get_collection(self, collection_name: str = Config.MONGO_COLLECTION_NAME) -> Collection:
        """Get a specific collection."""
        if self.client is None:
            self.connect()
        return self.db[collection_name]
        
    def close(self):
        """Close the connection."""
        if self.client:
            self.client.close()
            self.client = None
            print("🔌 MongoDB connection closed.")

# Global instance
db = MongoDB()
