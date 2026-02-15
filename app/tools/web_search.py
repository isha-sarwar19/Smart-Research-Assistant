from typing import List
from app.tools.base import BaseTool, ToolResult
from app.utils.logger import setup_logger
import requests

logger = setup_logger(__name__)

class WebSearchTool(BaseTool):
    """Search using Wikipedia AP"""

    def _get_name(self) -> str:
        return "web_search"

    def _get_description(self) -> str:
        return """Search Wikipedia for factual information."""

    def execute(self, query: str, max_results: int = 5) -> ToolResult:
        logger.info(f"🔎 Wikipedia searching for: {query}")

        try:
            url = "https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "list": "search",
                "srsearch": query,
                "format": "json"
            }
            headers = {
                "User-Agent": "SmartResearchAssistant/1.0 (mailto:isha.sarwar@vival.tech)"
            }
            response = requests.get(url, params=params, headers=headers)
            data = response.json()

            hits = data.get("query", {}).get("search", [])

            formatted_results = []
            for i, hit in enumerate(hits[:max_results]):
                title = hit.get("title", "")
                snippet = hit.get("snippet", "")
                page_url = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"

                formatted_results.append({
                    "position": i + 1,
                    "title": title,
                    "snippet": snippet,
                    "url": page_url
                })

            logger.info(f"✅ Wiki found {len(formatted_results)} results")

            return ToolResult(success=True, data=formatted_results)

        except Exception as e:
            logger.error(f"❌ Wikipedia search error: {str(e)}")
            return ToolResult(success=False, data=[], error=str(e))




# """
# FREE Web Search Tool
# Uses DuckDuckGo """

# from typing import List
# from duckduckgo_search import DDGS
# from app.tools.base import BaseTool, ToolResult
# from app.utils.logger import setup_logger

# logger = setup_logger(__name__)

# class WebSearchTool(BaseTool):
#     """Search web using DuckDuckGo (FREE, no limits!)"""
    
#     def _get_name(self) -> str:
#         return "web_search"
    
#     def _get_description(self) -> str:
#         return """Search the web for current information using DuckDuckGo.
#         Use this when you need recent news, statistics, or information 
#         beyond your knowledge. Returns top 5 results with titles and snippets."""
    
#     def execute(self, query: str, max_results: int = 5) -> ToolResult:
#         """
#         Search DuckDuckGo
        
#         Args:
#             query: Search query
#             max_results: Number of results (default 5)
            
#         Returns:
#             ToolResult with search results
#         """
#         logger.info(f"🔍 Searching DuckDuckGo for: {query}")
        
#         try:
#             # Create DuckDuckGo search instance
#             ddgs = DDGS()
            
#             # Search
#             results = list(ddgs.text(
#                 keywords=query,
#                 max_results=max_results
#             ))
            
#             # Format results
#             formatted_results = []
#             for i, result in enumerate(results):
#                 formatted_results.append({
#                     "position": i + 1,
#                     "title": result.get("title", ""),
#                     "url": result.get("href", ""),
#                     "snippet": result.get("body", "")
#                 })
            
#             logger.info(f"✅ Found {len(formatted_results)} results")
            
#             return ToolResult(
#                 success=True,
#                 data=formatted_results
#             )
            
#         except Exception as e:
#             logger.error(f"❌ Search failed: {str(e)}")
#             return ToolResult(
#                 success=False,
#                 data=[],
#                 error=str(e)
#             )