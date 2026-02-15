"""
FREE Web Scraper Tool
Extracts content from web pages
"""

import requests
from bs4 import BeautifulSoup
from app.tools.base import BaseTool, ToolResult
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

class WebScraperTool(BaseTool):
    """Scrape content from web pages"""
    
    def _get_name(self) -> str:
        return "web_scraper"
    
    def _get_description(self) -> str:
        return """Fetch and extract main text content from a webpage.
        Use this to read full articles or get detailed information 
        from specific URLs found in search results."""
    
    def execute(self, url: str, max_length: int = 5000) -> ToolResult:
        """
        Scrape webpage
        
        Args:
            url: Full URL to scrape
            max_length: Max characters to return
            
        Returns:
            ToolResult with extracted text
        """
        logger.info(f"📄 Scraping: {url}")
        
        try:
            # Fetch page
            headers = {
                "User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header']):
                element.decompose()
            
            # Find main content
            main_content = (
                soup.find('article') or 
                soup.find('main') or 
                soup.find('div', class_='content') or
                soup.body
            )
            
            if not main_content:
                return ToolResult(
                    success=False,
                    data="",
                    error="Could not find main content"
                )
            
            # Extract text
            text = main_content.get_text(separator='\n', strip=True)
            lines = [line.strip() for line in text.split('\n')]
            text = '\n'.join(line for line in lines if line)
            
            # Truncate
            if len(text) > max_length:
                text = text[:max_length] + "...\n[Truncated]"
            
            logger.info(f"✅ Extracted {len(text)} characters")
            
            return ToolResult(
                success=True,
                data=text
            )
            
        except Exception as e:
            logger.error(f"❌ Scraping failed: {str(e)}")
            return ToolResult(
                success=False,
                data="",
                error=str(e)
            )