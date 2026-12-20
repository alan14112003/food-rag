from typing import List, Dict, Any, Optional
import numpy as np
from .config import Config
from .utils import TextProcessor
from .data_loader import DataLoader
from .embedding import EmbeddingModel
from .vector_store import VectorStore

class RecipeRetriever:
    def __init__(self):
        self.data_loader = DataLoader()
        self.embedding_model = EmbeddingModel()
        self.vector_store = VectorStore()
        self.is_initialized = False
        
    def initialize(self, force_rebuild: bool = False):
        """Initialize the system, loading data and index."""
        self.data_loader.load_data()
        
        if not force_rebuild and self.vector_store.load():
            print("System initialized from existing index.")
        else:
            print("Building new index...")
            # Create embeddings
            texts = self.data_loader.get_combined_text()
            embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
            
            # Create and save index
            self.vector_store.create_index(embeddings)
            self.vector_store.save()
            print("System initialized with new index.")
            
        self.is_initialized = True
        
    def search(self, query: str, ingredients: Optional[List[str]] = None, top_k: int = Config.TOP_K) -> List[Dict[str, Any]]:
        """
        Search for recipes based on query.
        Prioritizes recipes containing user ingredients.
        """
        if not self.is_initialized:
            raise RuntimeError("Retriever not initialized. Call initialize() first.")
            
        # 1. Extract ingredients (use provided ingredients if available)
        if ingredients is not None:
            user_ingredients = ingredients
        else:
            user_ingredients = TextProcessor.extract_ingredients(query)
        
        print(f"Extracted ingredients: {user_ingredients}")
        
        # 2. Semantic Search (Get a larger pool of candidates)
        # We get 5x top_k to ensure we have enough candidates to filter/rerank
        query_embedding = self.embedding_model.encode(query)
        scores, indices = self.vector_store.search(query_embedding, top_k * 5)
        
        candidates = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1: continue
            recipe = self.data_loader.get_recipe(idx)
            candidates.append({
                'index': idx,
                'score': float(score),
                'recipe': recipe
            })
            
        # 3. Re-ranking Logic (Strict Tiering)
        # Tier 1: Match ALL ingredients
        # Tier 2: Match SOME ingredients (sorted by count)
        # Tier 3: Semantic match only
        
        ranked_results = []
        
        for candidate in candidates:
            recipe_ingredients_text = candidate['recipe']['ingredients'].lower()
            match_count = 0
            missing = []
            matched = []
            
            for ing in user_ingredients:
                # Substring match against recipe ingredients text
                if ing.lower() in recipe_ingredients_text:
                    match_count += 1
                    matched.append(ing)
                else:
                    missing.append(ing)
            
            candidate['match_count'] = match_count
            candidate['matched_ingredients'] = matched
            candidate['missing_ingredients'] = missing
            candidate['is_full_match'] = (match_count == len(user_ingredients)) and (len(user_ingredients) > 0)
            
            ranked_results.append(candidate)
            
        # Sort logic:
        # 1. Full match (True > False)
        # 2. Match count (High > Low)
        # 3. Semantic score (High > Low)
        ranked_results.sort(key=lambda x: (
            x['is_full_match'],
            x['match_count'],
            x['score']
        ), reverse=True)
        
        return ranked_results[:top_k]
