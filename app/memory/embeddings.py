"""
FREE Embeddings
Uses Sentence Transformers (runs locally, no API needed!)
"""

from sentence_transformers import SentenceTransformer
from typing import List
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

class EmbeddingGenerator:
    """Generate embeddings using local model (FREE!)"""
    
    def __init__(self):
        logger.info("Loading embedding model (first time takes 30 seconds)...")
        # Load small, fast model (80MB)
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("✅ Embedding model loaded!")
    
    def create_embedding(self, text: str) -> List[float]:
        """
        Create embedding vector for text
        
        Args:
            text: Text to embed
            
        Returns:
            List of 384 floats (embedding vector)
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def create_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Create embeddings for multiple texts (faster)
        
        Args:
            texts: List of texts
            
        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()