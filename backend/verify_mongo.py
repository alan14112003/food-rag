from core.db import db

def verify_mongo():
    print("Testing connection...")
    try:
        db.connect()
        collection = db.get_collection()
        
        count = collection.count_documents({})
        print(f"📊 Found {count} documents.")
        
        if count == 0:
            print("⚠️ Collection is empty. You need to run ingest_data.py.")
        else:
            print("✅ Data exists.")
            
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")

if __name__ == "__main__":
    verify_mongo()
