import pandas as pd
import os
from typing import Optional, List, Dict
from .config import Config
from .utils import TextProcessor
from .db import db

class DataLoader:
    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        
    def load_data(self) -> pd.DataFrame:
        """Load data from MongoDB into DataFrame (for compatibility)."""
        try:
            collection = db.get_collection()
        except Exception as e:
            raise ConnectionError(f"MongoDB not connected: {e}")
            
        print("Loading data from MongoDB...")
        # Fetch all recipes
        cursor = collection.find({}, {'_id': 1, 'Title': 1, 'Cleaned_Ingredients': 1, 'Instructions': 1, 'Image_Name': 1}).sort('_id', 1)
        
        # Convert to list then DataFrame
        recipes = list(cursor)
        
        if not recipes:
            print("⚠️ No recipes found in MongoDB. Please run ingest_data.py first.")
            self.df = pd.DataFrame(columns=['_id', 'Title', 'Cleaned_Ingredients', 'Instructions', 'Image_Name'])
            return self.df
            
        self.df = pd.DataFrame(recipes)
        
        # Ensure ID is string for consistency
        self.df['_id'] = self.df['_id'].astype(str)
        
        self.df.fillna('', inplace=True)
        
        print(f"Loaded {len(self.df)} recipes from MongoDB.")
        return self.df
        
    def get_combined_text(self) -> list:
        """Generate combined text for embedding on demand."""
        if self.df is None:
            return []
        return [
            f"{TextProcessor.preprocess(row['Title'])} {TextProcessor.preprocess(row['Cleaned_Ingredients'])}"
            for _, row in self.df.iterrows()
        ]
        
    def get_recipe(self, index: int) -> dict:
        """Get recipe details by index (from loaded DataFrame)."""
        if self.df is None:
            raise ValueError("Data not loaded. Call load_data() first.")
            
        row = self.df.iloc[index]
        return {
            'id': str(row['_id']), # Use MongoDB ObjectId as string
            'title': row['Title'],
            'ingredients': row['Cleaned_Ingredients'],
            'instructions': row['Instructions'],
            'image_name': row['Image_Name']
        }
