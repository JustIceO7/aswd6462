class BaseProvider:
    """
    Defines the interface that all LLM providers must implement.
    """
    def start_chat(self, system_instruction, tools):
        raise NotImplementedError

    def send_user_message(self, session, content):
        raise NotImplementedError

    def send_tool_results(self, session, results):
        raise NotImplementedError

    def extract_text(self, response):
        raise NotImplementedError

    def extract_tool_calls(self, response):
        return []

class ProviderError(RuntimeError):
    """
    Represents an error raised during LLM provider operations.
    """
    pass