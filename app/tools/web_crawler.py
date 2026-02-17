"""
Web Crawler Tool
Discovers and extracts content from multiple linked pages
"""
import requests
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from typing import Set, List, Dict
from app.tools.base import BaseTool, ToolResult
from app.utils.logger import setup_logger
logger = setup_logger(__name__)
class WebCrawlerTool(BaseTool):
    """Crawl a website to discard deep information"""
    
    def _get_name(self) -> str:
        return "web_crawler"
    
    def _get_description(self) -> str:
        return """Crawl a website starting from a specific URL.
        Use this when you need 'Deep Research' or need to explore a topic comprehensively.
        This tool follows links to find more information automatically."""
    
    def execute(self, url: str, max_depth: int = 2, max_pages: int = 5) -> ToolResult:
        """
        Crawl website
        
        Args:
            url: Starting URL
            max_depth: How many links deep to go (default 2)
            max_pages: Max number of pages to visit (safety limit)
        """
        logger.info(f"🕸️ Starting crawl at: {url} (Depth: {max_depth})")
        
        visited_urls: Set[str] = set()
        queue: List[Dict] = [{"url": url, "depth": 0}]
        results: List[Dict] = []
        
        # Base domain constraint (optional: stay on same site)
        base_domain = urlparse(url).netloc
        
        while queue and len(visited_urls) < max_pages:
            # Get next page from queue
            current = queue.pop(0)
            current_url = current["url"]
            current_depth = current["depth"]
            
            if current_url in visited_urls:
                continue
                
            logger.info(f"🕷️ Visiting: {current_url}")
            
            try:
                # Fetch page
                headers = {"User-Agent": "ResearchBot/1.0"}
                response = requests.get(current_url, headers=headers, timeout=5)
                
                if response.status_code != 200:
                    continue
                    
                # Parse
                soup = BeautifulSoup(response.text, 'lxml')
                
                # Extract Content (Simple text extraction)
                # Remove scripts/styles
                for script in soup(["script", "style", "nav", "footer"]):
                    script.decompose()
                    
                text = soup.get_text(separator=' ', strip=True)[:2000] # Limit per page
                
                results.append({
                    "url": current_url,
                    "title": soup.title.string if soup.title else "No Title",
                    "content": text
                })
                
                visited_urls.add(current_url)
                
                # Find Links (if depth allows)
                if current_depth < max_depth:
                    for link in soup.find_all('a', href=True):
                        href = link['href']
                        full_url = urljoin(current_url, href)
                        
                        # Filter: Only crawl same domain to avoid going to Facebook/Twitter
                        if urlparse(full_url).netloc == base_domain:
                            if full_url not in visited_urls:
                                queue.append({
                                    "url": full_url, 
                                    "depth": current_depth + 1
                                })
                                
                # Be polite
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Failed to crawl {current_url}: {e}")
                continue
        
        # Format final output
        final_report = f"Crawl Report for {url}\\n"
        final_report += f"Pages Visited: {len(results)}\\n\\n"
        
        for page in results:
            final_report += f"--- Page: {page['title']} ---\\n"
            final_report += f"URL: {page['url']}\\n"
            final_report += f"Content: {page['content']}...\\n\\n"
            
        return ToolResult(success=True, data=final_report)