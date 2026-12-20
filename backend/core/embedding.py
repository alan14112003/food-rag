from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union
from .config import Config

class EmbeddingModel:
    def __init__(self, model_name: str = Config.MODEL_NAME):
        self.model_name = model_name
        self.model = None
        
    def load_model(self):
        """Lazy load the model with local cache optimization."""
        if self.model is None:
            print(f"Loading embedding model: {self.model_name}...")
            try:
                self.model = SentenceTransformer(self.model_name, local_files_only=True)
            except Exception:
                self.model = SentenceTransformer(self.model_name)
            
    def encode(self, texts: Union[str, List[str]], show_progress_bar: bool = False) -> np.ndarray:
        """Generate embeddings for texts."""
        self.load_model()
        
        if isinstance(texts, str):
            texts = [texts]
            
        embeddings = self.model.encode(texts, show_progress_bar=show_progress_bar)
        
        # Normalize embeddings for cosine similarity
        if len(embeddings.shape) == 1:
            embeddings = embeddings.reshape(1, -1)
            
        # Normalize L2
        norm = np.linalg.norm(embeddings, axis=1, keepdims=True)
        embeddings = embeddings / norm
        
        return embeddings.astype('float32')
