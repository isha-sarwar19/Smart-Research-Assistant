"""
API Request/Response Models
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class QueryRequest(BaseModel):
    """User query request"""
    query: str = Field(..., description="User's question", min_length=1)
    session_id: Optional[str] = Field(None, description="Session ID for conversation tracking")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is Python programming?",
                "session_id": "user_123"
            }
        }

class QueryResponse(BaseModel):
    """Agent response"""
    success: bool
    answer: str
    session_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "answer": "Python is a high-level programming language...",
                "session_id": "user_123",
                "metadata": {
                    "tools_used": ["web_search"],
                    "response_time": 3.5
                }
            }
        }

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    model: str
