"""
Agent Orchestrator - FREE VERSION
Coordinates everything using free resources
"""

import re
import json
import os
from typing import List, Dict, Any
from datetime import datetime
from app.core.groq_agent import GroqAgent
from app.tools.web_search import WebSearchTool
from app.tools.web_scraper import WebScraperTool
from app.tools.web_crawler import WebCrawlerTool
from app.memory.long_term import LongTermMemory
from app.utils.logger import setup_logger
from config.settings import settings

logger = setup_logger(__name__)

class AgentOrchestrator:
    """Main agent coordinator"""
    
    def __init__(self):
        logger.info("🚀 Initializing Agent Orchestrator...")
        
        # Optional: Disable Chroma telemetry (removes warning logs)
        os.environ["CHROMA_TELEMETRY"] = "False"
        
        # Initialize LLM
        logger.info("Initializing Groq agent...")
        self.llm = GroqAgent()
        
        # Initialize tools
        self.tools = {
            "web_search": WebSearchTool(),
            "web_scraper": WebScraperTool(),
            "web_crawler": WebCrawlerTool(),
        }
        
        # Initialize memory
        self.memory = LongTermMemory()
        
        logger.info("✅ Orchestrator ready!")
    
    def run(self, user_query: str) -> str:
        """
        Main agent execution loop
        """
        logger.info(f"💬 User Query: {user_query}")
        
        # Search memory for context
        relevant_memories = self.memory.search(user_query, n_results=2)
        memory_context = self._format_memories(relevant_memories)
        
        # Initialize conversation
        messages = [
            {
                "role": "user",
                "content": self._create_system_prompt(memory_context, user_query)
            }
        ]
        
        iteration = 0
        conversation_history = []
        
        while iteration < settings.max_iterations:
            iteration += 1
            logger.info(f"🔄 Iteration {iteration}/{settings.max_iterations}")
            
            try:
                response = self.llm.chat(messages)
                logger.debug(f"LLM Response: {response[:200]}...")
            except Exception as e:
                logger.error(f"LLM error: {e}")
                return f"Sorry, I encountered an error: {str(e)}"
            
            # Parse tool call (FIXED VERSION)
            tool_match = self._parse_tool_call(response)
            
            if tool_match:
                tool_name = tool_match["tool"]
                tool_args = tool_match["args"]
                
                logger.info(f"🛠️  Calling tool: {tool_name}")
                
                result = self._execute_tool(tool_name, tool_args)

                # Skip if no data
                if not result.get("data"):
                    logger.info("⚠ No results from tool — skipping injection")
                    # If it's the last iteration and we have a response, just return it
                    if iteration == settings.max_iterations:
                        return response
                    continue # Continue to next iteration or retry

                # Inject tool result back into conversation
                messages.append({
                    "role": "model",
                    "content": response
                })
                messages.append({
                    "role": "user",
                    "content": f"Tool result:\n{json.dumps(result, indent=2)}\n\nNow use this information to answer the original question."
                })
                
                conversation_history.append(f"Tool: {tool_name}")
                conversation_history.append(f"Result: {str(result)[:100]}...")
                
            elif "TOOL:" in response:
                # AI tried to use a tool but format was wrong
                logger.warning("⚠️ Tool call detected but parsing failed")
                logger.warning(f"Response snippet: {response[:300]}")
                
                # Give AI another chance with clearer instructions
                messages.append({
                    "role": "model",
                    "content": response
                })
                messages.append({
                    "role": "user",
                    "content": """Your tool call format was incorrect. Use EXACTLY this format:

TOOL: web_search
ARGS: {"query": "your query here"}

Do NOT add _MSG, _ARGS, or any other text. Try again with the correct format."""
                })
                continue
                
            else:
                logger.info("✅ Final answer generated")
                
                self._save_to_memory(user_query, response, conversation_history)
                return response
        
        return "I apologize, but I need more iterations to answer this properly. Could you rephrase your question?"
    

    def _create_system_prompt(self, memory_context: str, user_query: str) -> str:
        """Create system prompt with intent classification"""

        tools_description = """
Available Tools (use EXACT format shown):

1. web_search - Search the web for information
   Format (COPY EXACTLY):
   TOOL: web_search
   ARGS: {"query": "your search query"}

2. web_scraper - Extract content from a specific URL
   Format (COPY EXACTLY):
   TOOL: web_scraper
   ARGS: {"url": "https://example.com"}

3. web_crawler - Deep research by crawling multiple pages
   Format (COPY EXACTLY):
   TOOL: web_crawler
   ARGS: {"url": "https://example.com", "max_depth": 2}

CRITICAL FORMATTING RULES:
- Use EXACTLY "TOOL: web_search" NOT "TOOL: web_search_MSG" or any variation
- Use EXACTLY "ARGS: {" with proper JSON format
- Do NOT add any text, explanation, or comments after the JSON
- Do NOT say "please wait" or "I'm searching" after the tool call
- Just output the TOOL and ARGS lines, nothing else

✅ CORRECT Example:
TOOL: web_search
ARGS: {"query": "Vaival Technologies company"}

❌ WRONG Examples:
TOOL: web_search_MSG
ARGS {"query": "Vaival"}
TOOL: web_search
ARGS: {"query": "Vaival"} - Searching now...

When to use each tool:
- Use web_search for factual information, definitions, or finding relevant pages
- Use web_crawler when you need Deep Research or comprehensive topic exploration
- Use web_scraper when web_search returns specific URLs you need to read
- Use the returned title, snippet, and URL in your reasoning

You MUST only use the actual results returned by tools.
You MUST NOT answer from internal knowledge IF the user asks for specific facts/research.
"""

        context = f"""You are a smart research assistant with access to web search and web scraping.

{tools_description}

Relevant memory context:
{memory_context}

User Question: {user_query}

Instructions:
1. **Analyze the User's Request**:
   - **CHAT MODE**: If the user is just chatting (e.g., "Hi", "How are you", "Good morning"), answering a simple question, or asking for general advice that doesn't need citations, **answer directly**. DO NOT use tools.
   - **RESEARCH MODE**: If the user asks for specific facts, news, data, or complex topics (e.g., "Latest AI news", "Who follows who"), use `web_search` to find information.

2. **Execution**:
   - If **CHAT MODE**: Write a helpful, friendly response.
   - If **RESEARCH MODE**:
     - Use `web_search` to find relevant pages.
     - Use `web_scraper` to read high-quality content if needed.
     - Synthesize information and provide a comprehensive answer with citations.

3. **Constraints**:
   - Do NOT search for simple greetings.
   - Do NOT search if the user just says "Thanks" or "Okay".
   - ALWAYS search if the user asks for "latest", "current", "news", or specific entity information.

Think step by step. If you need a tool, call it. If not, answer directly."""

        return context


    # ✅ IMPROVED TOOL PARSER (MORE ROBUST)
    def _parse_tool_call(self, response: str) -> Dict[str, Any] | None:
        """
        Robust tool call parser that handles various formats.
        Extracts TOOL and JSON ARGS with flexibility.
        """
        try:
            # Pattern to match TOOL: followed by tool name (capture base name)
            tool_pattern = r"TOOL:\s*(\w+)"
            # Pattern to match ARGS: followed by JSON (handles multiline)
            args_pattern = r"ARGS:\s*(\{[^}]*\})"
            
            tool_match = re.search(tool_pattern, response, re.IGNORECASE)
            args_match = re.search(args_pattern, response, re.DOTALL)
            
            if not tool_match or not args_match:
                return None
            
            # Extract tool name and remove any suffixes like _MSG, _ARGS
            tool_name_raw = tool_match.group(1)
            tool_name = tool_name_raw.replace("_MSG", "").replace("_ARGS", "").strip()
            
            # Validate tool name against available tools
            valid_tools = ["web_search", "web_scraper", "web_crawler"]
            if tool_name not in valid_tools:
                logger.warning(f"Invalid tool name: {tool_name} (raw: {tool_name_raw})")
                return None
            
            # Extract and parse JSON args
            args_str = args_match.group(1).strip()
            tool_args = json.loads(args_str)
            
            logger.info(f"✅ Parsed tool: {tool_name} with args: {tool_args}")
            
            return {
                "tool": tool_name,
                "args": tool_args
            }
        
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            if 'args_str' in locals():
                logger.error(f"Failed to parse JSON: {args_str}")
            return None
        except Exception as e:
            logger.error(f"Unexpected parsing error: {e}")
            return None
    
    
    def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool"""
        
        tool = self.tools.get(tool_name)
        if not tool:
            return {"error": f"Unknown tool: {tool_name}"}
        
        try:
            result = tool.execute(**args)
            return {
                "success": result.success,
                "data": result.data,
                "error": result.error
            }
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"error": str(e)}
    
    
    def _format_memories(self, memories: List[Dict]) -> str:
        """Format memory context"""
        if not memories:
            return ""
        
        context = "Relevant past context:\n"
        for mem in memories:
            context += f"- {mem['text'][:150]}...\n"
        
        return context
    
    
    def _save_to_memory(self, query: str, response: str, history: List[str]):
        """Save conversation to memory"""
        
        doc_id = f"conv_{datetime.now().isoformat()}"
        combined = f"Q: {query}\nA: {response}\nSteps: {'; '.join(history)}"
        
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "query": query[:100]
        }
        
        try:
            self.memory.add(combined, metadata, doc_id)
            logger.info("💾 Saved to memory")
        except Exception as e:
            logger.error(f"Memory save error: {e}")



























# import re
# import json
# from typing import List, Dict, Any
# from datetime import datetime
# from app.core.groq_agent import GroqAgent
# from app.tools.web_search import WebSearchTool
# from app.tools.web_scraper import WebScraperTool
# from app.memory.long_term import LongTermMemory
# from app.utils.logger import setup_logger
# from config.settings import settings

# logger = setup_logger(__name__)

# class AgentOrchestrator:
#     """Main agent coordinator"""
    
#     def __init__(self):
#         logger.info("🚀 Initializing Agent Orchestrator...")
        
#         # Initialize LLM
#         logger.info("Initializing Groq agent...")
#         self.llm = GroqAgent()
        
#         # Initialize tools
#         self.tools = {
#             "web_search": WebSearchTool(),
#             "web_scraper": WebScraperTool(),
#         }
        
#         # Initialize memory
#         self.memory = LongTermMemory()
        
#         logger.info("✅ Orchestrator ready!")
    
#     def run(self, user_query: str) -> str:
#         """
#         Main agent execution loop
        
#         Args:
#             user_query: User's question
            
#         Returns:
#             Final response
#         """
#         logger.info(f"💬 User Query: {user_query}")
        
#         # Search memory for context
#         relevant_memories = self.memory.search(user_query, n_results=2)
#         memory_context = self._format_memories(relevant_memories)
        
#         # Initialize conversation
#         messages = [
#             {
#                 "role": "user",
#                 "content": self._create_system_prompt(memory_context, user_query)
#             }
#         ]
        
#         # Agent loop
#         iteration = 0
#         conversation_history = []
        
#         while iteration < settings.max_iterations:
#             iteration += 1
#             logger.info(f"🔄 Iteration {iteration}/{settings.max_iterations}")
            
#             # Get LLM response
#             try:
#                 response = self.llm.chat(messages)
#                 logger.debug(f"LLM Response: {response[:200]}...")
#             except Exception as e:
#                 logger.error(f"LLM error: {e}")
#                 return f"Sorry, I encountered an error: {str(e)}"
            
#             # Check if LLM wants to use a tool
#             tool_match = self._parse_tool_call(response)
            
#             if tool_match:
#                 tool_name = tool_match["tool"]
#                 tool_args = tool_match["args"]
                
#                 logger.info(f"🛠️  Calling tool: {tool_name}")
                
#                 # Execute tool(if no data returned from wikipedia search, skip scrape)
#                 result = self._execute_tool(tool_name, tool_args)
                
#                 # Add to conversation
#                 messages.append({
#                     "role": "model",
#                     "content": response
#                 })
#                 messages.append({
#                     "role": "user",
#                     "content": f"Tool result:\n{json.dumps(result, indent=2)}\n\nNow use this information to answer the original question."
#                 })
                
#                 conversation_history.append(f"Tool: {tool_name}")
#                 conversation_history.append(f"Result: {str(result)[:100]}...")
                
#             else:
#                 # Final answer
#                 logger.info("✅ Final answer generated")
                
#                 # Save to memory
#                 self._save_to_memory(user_query, response, conversation_history)
                
#                 return response
        
#         return "I apologize, but I need more iterations to answer this properly. Could you rephrase your question?"
    
#     def _create_system_prompt(self, memory_context: str, user_query: str) -> str:
#         """Create comprehensive system prompt"""
        
#         tools_description = """
# Available Tools (use EXACT format shown):

# 1. web_search - Search the web
#    Format: TOOL: web_search
#            ARGS: {"query": "your search query"}

# 2. web_scraper - Extract content from URL
#    Format: TOOL: web_scraper
#            ARGS: {"url": "https://example.com"}

# How to use tools:
# - When you need factual information, or definitions, use web_search
# - When web_search returns relevant pages with URLs, use web_scraper
# - use the returned title, snippet, and URL in your reasoning
# """
        
#         context = f"""You are a helpful research assistant with access to web search and scraping.

# {tools_description}

# {memory_context}

# User Question: {user_query}

# Instructions:
# 1. If you need current information, use web_search
# 2. If search gives you relevant URLs, use web_scraper to read them
# 3. Synthesize information and provide a comprehensive answer
# 4. Cite your sources with URLs
# 5. If you have enough information, provide your final answer WITHOUT calling more tools

# Think step by step and decide if you need to use a tool or can answer directly."""
        
#         return context
    
#     def _parse_tool_call(self, response: str) -> Dict[str, Any] | None:
#         """
#         Parse tool calls from LLM response
#         Expected format: 
#         TOOL: <tool_name>
#         ARGS: <json_args>
#         """
#         try:
#             if "TOOL:" in response and "ARGS:" in response:
#                 lines = response.split('\n')
#                 tool_name = ""
#                 tool_args = {}
                
#                 for i, line in enumerate(lines):
#                     if "TOOL:" in line:
#                         tool_name = line.split("TOOL:")[1].strip()
#                     if "ARGS:" in line:
#                         # Join all subsequent lines to get full JSON content
#                         args_str = " ".join(lines[i:]).split("ARGS:")[1].strip()
#                         # Clean up any markdown code blocks if present
#                         args_str = args_str.replace("```json", "").replace("```", "").strip()
#                         tool_args = json.loads(args_str)
#                         break
                
#                 if tool_name and tool_args:
#                     return {"tool": tool_name, "args": tool_args}
            
#             return None
#         except Exception as e:
#             logger.error(f"Error parsing tool call: {e}")
#             return None
    
#     def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
#         """Execute a tool"""
        
#         tool = self.tools.get(tool_name)
#         if not tool:
#             return {"error": f"Unknown tool: {tool_name}"}
        
#         try:
#             result = tool.execute(**args)
#             return {
#                 "success": result.success,
#                 "data": result.data,
#                 "error": result.error
#             }
#         except Exception as e:
#             logger.error(f"Tool execution error: {e}")
#             return {"error": str(e)}
    
#     def _format_memories(self, memories: List[Dict]) -> str:
#         """Format memory context"""
#         if not memories:
#             return ""
        
#         context = "Relevant past context:\n"
#         for mem in memories:
#             context += f"- {mem['text'][:150]}...\n"
        
#         return context
    
#     def _save_to_memory(self, query: str, response: str, history: List[str]):
#         """Save conversation to memory"""
        
#         doc_id = f"conv_{datetime.now().isoformat()}"
#         combined = f"Q: {query}\nA: {response}\nSteps: {'; '.join(history)}"
        
#         metadata = {
#             "timestamp": datetime.now().isoformat(),
#             "query": query[:100]
#         }
        
#         try:
#             self.memory.add(combined, metadata, doc_id)
#             logger.info("💾 Saved to memory")
#         except Exception as e:
#             logger.error(f"Memory save error: {e}")