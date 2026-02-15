"""
FREE Long-Term Memory
Uses ChromaDB (local, no API key needed!)
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any
from app.memory.embeddings import EmbeddingGenerator
from app.utils.logger import setup_logger
from config.settings import settings

logger = setup_logger(__name__)

class LongTermMemory:
    """Vector database memory using ChromaDB"""
    
    def __init__(self):
        logger.info("Initializing long-term memory...")
        
        # Initialize embedding generator
        self.embedder = EmbeddingGenerator()
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=settings.vector_db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="conversations",
            metadata={"description": "Agent conversation history"}
        )
        
        logger.info(f"✅ Memory ready with {self.collection.count()} items")
    
    def add(self, text: str, metadata: Dict[str, Any], doc_id: str):
        """Add text to memory"""
        logger.debug(f"Adding to memory: {doc_id}")
        
        # Create embedding
        embedding = self.embedder.create_embedding(text)
        
        # Add to ChromaDB
        self.collection.add(
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search memory for relevant conversations"""
        logger.info(f"Searching memory for: {query[:50]}...")
        
        # Create query embedding
        query_embedding = self.embedder.create_embedding(query)
        
        # Search ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    "id": results['ids'][0][i],
                    "text": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i]
                })
        
        logger.info(f"Found {len(formatted_results)} memories")
        return formatted_results