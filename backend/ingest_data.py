import pandas as pd
from core.config import Config
from core.model.recipe import Recipe
from core.db import db
import sys

def ingest_data():
    print("🚀 Starting data ingestion...")
    
    # Connect to MongoDB
    try:
        collection = db.get_collection()
    except Exception as e:
        sys.exit(1)
        
    # Read CSV
    try:
        print(f"📖 Reading CSV from {Config.DATA_PATH}...")
        df = pd.read_csv(Config.DATA_PATH)
        df.fillna('', inplace=True)
        print(f"✅ Loaded {len(df)} recipes from CSV.")
    except Exception as e:
        print(f"❌ Failed to read CSV: {e}")
        sys.exit(1)
        
    # Prepare data for insertion
    recipes_to_insert = []
    print("🔄 Processing data...")
    
    for _, row in df.iterrows():
        try:
            # Use Pydantic for validation
            recipe = Recipe(
                Title=row['Title'],
                Cleaned_Ingredients=row['Cleaned_Ingredients'],
                Instructions=row['Instructions'],
                Image_Name=row['Image_Name']
            )
            recipes_to_insert.append(recipe.model_dump(by_alias=True))
        except Exception as e:
            # print(f"⚠️ Skipping row due to error: {e}")
            pass
            
    if not recipes_to_insert:
        print("❌ No valid recipes to insert.")
        sys.exit(1)
        
    # Insert into MongoDB
    try:
        # Clear existing data
        collection.delete_many({})
        print("🗑️ Cleared existing data in collection.")
        
        result = collection.insert_many(recipes_to_insert)
        print(f"✅ Successfully inserted {len(result.inserted_ids)} recipes.")
        
        # Create index on Title
        collection.create_index("Title")
        print("✅ Created index on 'Title'.")
        
    except Exception as e:
        print(f"❌ Failed to insert data: {e}")
        sys.exit(1)
        
    print("🎉 Data ingestion complete!")

if __name__ == "__main__":
    ingest_data()
