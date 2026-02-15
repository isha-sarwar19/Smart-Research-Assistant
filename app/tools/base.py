"""
Base Tool Class
All tools inherit from this
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from pydantic import BaseModel
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

class ToolResult(BaseModel):
    """Standardized tool result"""
    success: bool
    data: Any
    error: str | None = None

class BaseTool(ABC):
    """Abstract base class for all tools"""
    
    def __init__(self):
        self.name = self._get_name()
        self.description = self._get_description()
        logger.debug(f"Initialized tool: {self.name}")
    
    @abstractmethod
    def _get_name(self) -> str:
        """Return tool name"""
        pass
    
    @abstractmethod
    def _get_description(self) -> str:
        """Return tool description"""
        pass
    
    @abstractmethod
    def execute(self, **kwargs) -> ToolResult:
        """Execute tool logic"""
        pass