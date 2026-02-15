from app.tools.web_search import WebSearchTool

tool = WebSearchTool()
result = tool.execute(query="Python programming")

print(f"Success: {result.success}")
print(f"Results: {len(result.data)}")
for item in result.data[:2]:
    print(f"- {item['title']}")