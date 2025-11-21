from sentence_transformers import SentenceTransformer
import numpy as np
from config import EMBEDDING_MODEL_NAME

class EmbeddingModel:
    def __init__(self, model_name: str = EMBEDDING_MODEL_NAME):
        self.model = SentenceTransformer(model_name)
    
    def encode(self, texts: list[str]) -> np.ndarray:
        """Encode texts to embeddings"""
        return self.model.encode(texts)
    
    def encode_single(self, text: str) -> np.ndarray:
        """Encode single text to embedding"""
        return self.model.encode([text])[0]
    
    @property
    def embedding_dim(self) -> int:
        """Get embedding dimension"""
        # Create a dummy encoding to get dimension
        dummy = self.model.encode(["test"])
        return len(dummy[0])