import json
import re
from langchain_tavily import TavilySearch
from settings import get_settings
from langchain_core.tools import tool

settings = get_settings()

_tavily_search = TavilySearch(
    max_results=3,
    topic="general",
    include_raw_content=True,
    tavily_api_key=settings.TAVILY_API_KEY,
)


def _clean_text(text: str) -> str:
    if not isinstance(text, str):
        text = str(text)
    text = text.replace("\n", " ")
    text = re.sub(r"!?\[[^\]]*\]\([^\)]*\)", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _clean_snippet(text: str, max_length: int = 3000) -> str:
    cleaned = _clean_text(text)
    if len(cleaned) > max_length:
        return cleaned[: max_length - 1].rstrip() + "…"
    return cleaned


def _clean_raw_content(text: str, max_length: int = 5000) -> str:
    cleaned = _clean_text(text)
    if len(cleaned) > max_length:
        return cleaned[: max_length - 1].rstrip() + "…"
    return cleaned


@tool
def web_search(query: str) -> str:
    """Search the web to find relevant webpages and answer general questions. Returns a concise summary.
    
    param query: The search query or question to be answered.
    
    return: A concise summary of the search results, including relevant snippets and follow-up questions.
    """
    
    results_data = _tavily_search.invoke({"query": query})

    answer = results_data.get("answer")
    follow_up = results_data.get("follow_up_questions")
    results = results_data.get("results") or []

    lines = [f"Search results for: {query}"]

    if answer:
        lines.append("Direct answer:")
        lines.append(_clean_snippet(str(answer), max_length=500))
        lines.append("")

    if results:
        for index, item in enumerate(results, start=1):
            title = item.get("title") or "(no title)"
            url = item.get("url") or "(no url)"
            content = item.get("content") or item.get("snippet") or "(no snippet)"
            raw_content = item.get("raw_content")
            score = item.get("score")
            lines.append(f"Result {index}:")
            lines.append(f"Title: {title}")
            lines.append(f"URL: {url}")
            lines.append(f"Snippet: {_clean_snippet(content)}")
            if raw_content:
                lines.append("Raw content:")
                lines.append(_clean_raw_content(raw_content, max_length=500))
            if score is not None:
                lines.append(f"Score: {score}")
            lines.append("")
    else:
        lines.append("No relevant search results found.")

    if follow_up:
        lines.append("Follow-up questions:")
        if isinstance(follow_up, list):
            for q in follow_up:
                lines.append(f"- {q}")
        else:
            lines.append(str(follow_up))

    formatted_result = "\n".join(lines)
    print(formatted_result)
    return formatted_result

# print(search_tool("Is franch crow is B2B?"))