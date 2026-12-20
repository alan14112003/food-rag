import faiss
import numpy as np
import os
import pickle
from typing import Tuple, Optional
from .config import Config

class VectorStore:
    def __init__(self, index_path: str = Config.FAISS_INDEX_PATH):
        self.index_path = index_path
        self.index: Optional[faiss.Index] = None
        self.dimension: Optional[int] = None
        
    def create_index(self, embeddings: np.ndarray):
        """Create a new FAISS index."""
        self.dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(self.dimension)
        self.index.add(embeddings)
        
    def save(self):
        """Save index to disk."""
        if self.index is None:
            raise ValueError("Index not created.")
            
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        print(f"Index saved to {self.index_path}")
        
    def load(self) -> bool:
        """Load index from disk."""
        if not os.path.exists(self.index_path):
            return False
            
        print(f"Loading index from {self.index_path}...")
        self.index = faiss.read_index(self.index_path)
        return True
        
    def search(self, query_embedding: np.ndarray, k: int) -> Tuple[np.ndarray, np.ndarray]:
        """Search for similar vectors."""
        if self.index is None:
            raise ValueError("Index not loaded or created.")
            
        return self.index.search(query_embedding, k)
