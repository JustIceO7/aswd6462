import json
import logging
from typing import Any, Dict, List

from .providers.base import ProviderError
from .providers.selector import get_llm_provider

logger = logging.getLogger(__name__)

MAX_TOOL_RETRIES = 3
FALLBACK = "Sorry, I couldn't answer that."

SYSTEM_PROMPT = (
    "You are a movie assistant. Use the available tools to search for movie queries "
    "and answer questions only using the information returned by those tools. "
    "Do not make up information. If no relevant results are found, say so. "
    "Always provide a complete, natural-language answer."
)

def _tool_specs() -> List[Dict[str, Any]]:
    return [{
        "name": "search_movies",
        "description": "Search movies using the provided filters.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Movie title to search for."
                },
                "genre": {
                    "type": "string",
                    "description": "Movie genre to filter by, such as Action, Comedy, or Drama."
                },
                "actor": {
                    "type": "string",
                    "description": "Actor name to search for in the movie cast."
                },
                "director": {
                    "type": "string",
                    "description": "Director name to filter movies by."
                },
                "year_from": {
                    "type": "integer",
                    "minimum": 1900,
                    "maximum": 2100,
                    "description": "Minimum release year (inclusive)."
                },
                "year_to": {
                    "type": "integer",
                    "minimum": 1900,
                    "maximum": 2100,
                    "description": "Maximum release year (inclusive)."
                },
                "rating_min": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10,
                    "description": "Minimum movie rating (inclusive)."
                },
                "rating_max": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 10,
                    "description": "Maximum movie rating (inclusive)."
                },
                "sort_by": {
                    "type": "string",
                    "enum": ["rating", "year"],
                    "description": "Sort results by rating (highest first) or release year."
                },
                "limit": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Maximum number of movies to return (1-100)."
                },
            },
            "additionalProperties": False, # Safety net to prevent unlisted parameters from being added
        },
    }]

class MovieAgent:
    """
    Agent to handle user queries by performing SQL operations on the database.
    """
    def __init__(self, movie_repository):
        self.movie_repository = movie_repository
        self.tool_specs = _tool_specs()

    def run(self, message: str) -> str:
        try:
            provider = get_llm_provider("gemini", "gemini-3.5-flash-lite")  # Hardcoded to Gemini for now. Can be changed to reference configs.

            chat = provider.start_chat(SYSTEM_PROMPT, self.tool_specs)
            response = provider.send_user_message(chat, message)

            for _ in range(MAX_TOOL_RETRIES):
                tool_calls = provider.extract_tool_calls(response)

                if not tool_calls:
                    break

                results = []
                for call in tool_calls:
                    name = call.get("name")
                    args = call.get("args", {})

                    result = self._run_tool(name, args)
                    logger.info("Tool returned: %s", result)

                    results.append({
                        "id": call.get("id"),
                        "name": name,
                        "content": json.dumps(result, default=str),
                    })

                response = provider.send_tool_results(chat, results)
                logger.info("Response after tool execution: %s", response)

            if provider.extract_tool_calls(response):
                logger.warning("Maximum tool calls reached.")
                return FALLBACK

            answer = provider.extract_text(response) or FALLBACK
            logger.info("Agent response: %s", answer)
            return answer

        except ProviderError as e:
            logger.exception("Provider error: %s", e)
            return str(e)

    def _run_tool(self, name: str, args: Dict[str, Any]) -> Any:
        logger.info("Tool call: %s %s", name, args)

        if name == "search_movies":
            try:
                return self.movie_repository.search_movies(**args)
            except TypeError:
                logger.warning("Invalid arguments for search_movies: %s", args)
                return {"error": "Invalid arguments"}
            except Exception:
                logger.exception("search_movies failed with arguments: %s", args)
                return {"error": "Movie search is unavailable"}

        logger.warning("Unknown tool: %s", name)
        return {"error": f"Unknown tool: {name}"}