import json
import logging

from google import genai
from google.genai import types

from .base import BaseProvider, ProviderError

logger = logging.getLogger(__name__)

class GeminiProvider(BaseProvider):
    def __init__(self, api_key: str, model: str) -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def start_chat(self, system_instruction: str, tools: list[dict]):
        declarations = [
            types.FunctionDeclaration(
                name=tool["name"],
                description=tool["description"],
                parameters_json_schema=tool["parameters"],
            )
            for tool in tools
        ]
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=[types.Tool(function_declarations=declarations)],
        )
        return self.client.chats.create(model=self.model, config=config)

    def send_user_message(self, session, content: str):
        return self._send(session, content)

    def send_tool_results(self, session, results: list[dict]):
        parts = [
            types.Part(
                function_response=types.FunctionResponse(
                    id=result["id"],
                    name=result["name"],
                    response={"movies": json.loads(result["content"])},
                )
            )
            for result in results
        ]
        return self._send(session, parts)

    def extract_text(self, response) -> str:
        return response.text or ""

    def extract_tool_calls(self, response) -> list[dict]:
        return [
            {"name": call.name, "args": dict(call.args or {}), "id": call.id}
            for call in response.function_calls or []
        ]

    def _send(self, session, content):
        try:
            return session.send_message(content)
        except Exception as e:
            logger.exception("Gemini call failed")
            raise ProviderError("The AI provider failed. Please try again.") from e