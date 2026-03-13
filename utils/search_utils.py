from tavily import TavilyClient
from config.config import TAVILY_API_KEY


client = TavilyClient(api_key=TAVILY_API_KEY)


def web_search(query):
    try:
        response = client.search(
            query=query,
            search_depth="basic",
            max_results=3
        )

        results = response.get("results", [])

        if not results:
            return "No results found for your query."

        formatted = ""
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            content = result.get("content", "No content")
            url = result.get("url", "")
            formatted += f"\n**Result {i}: {title}**\n{content}\nSource: {url}\n"

        return formatted.strip()

    except Exception as e:
        return f"Web search failed: {str(e)}"


def should_use_web_search(query):
    try:
        web_keywords = [
            "latest", "recent", "current", "today", "news",
            "update", "2024", "2025", "now", "live", "price",
            "stock", "weather", "trending", "new law", "amendment"
        ]
        query_lower = query.lower()
        return any(word in query_lower for word in web_keywords)
    except Exception as e:
        print(f"Error checking search trigger: {str(e)}")
        return False