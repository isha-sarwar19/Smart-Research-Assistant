"""
Application Settings - FREE Version
Uses Groq and local embeddings
"""

from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from pathlib import Path

class Settings(BaseSettings):
    """Application configuration"""
    
    # Groq API 
    groq_api_key: str
    model_name: str = "llama-3.3-70b-versatile"
    temperature: float = 0.7
    max_tokens: int = 2048
    
    # Agent Configuration
    max_iterations: int = 5
    
    # Paths
    vector_db_path: str = "./data/vector_db"
    logs_path: str = "./data/logs"
    
    # Updated config to suppress Pydantic 'model_' namespace warning
    model_config = ConfigDict(
        env_file=".env",
        protected_namespaces=('settings_',)
    )

# Create singleton
settings = Settings()

# Ensure directories exist
Path(settings.vector_db_path).mkdir(parents=True, exist_ok=True)
Path(settings.logs_path).mkdir(parents=True, exist_ok=True)
