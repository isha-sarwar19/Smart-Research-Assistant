from typing import List, Dict, Any
import groq
from config.settings import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

class GroqAgent:
    def __init__(self):
        """Initialize Groq Agent"""
        try:
            self.client = groq.Groq(
                api_key=settings.groq_api_key
            )
            self.model = settings.model_name
            logger.info(f"✅ Groq Agent initialized with model: {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize Groq Agent: {e}")
            raise

    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Send messages to Groq and get response
        
        Args:
            messages: List of conversation messages
                     Format: [{"role": "user"/"system"/"assistant", "content": "..."}]
        Returns:
            Model's response text
        """
        try:
            # Groq uses standard OpenAI-style message format
            # Ensure roles are mapped correctly if needed (Gemini used 'model', Groq uses 'assistant')
            formatted_messages = []
            for msg in messages:
                role = msg["role"]
                if role == "model":
                    role = "assistant"
                
                formatted_messages.append({
                    "role": role,
                    "content": msg["content"]
                })

            completion = self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=settings.temperature,
                max_tokens=settings.max_tokens,
                stream=False
            )
            
            return completion.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Groq API error: {str(e)}")
            raise
