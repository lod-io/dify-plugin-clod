from collections.abc import Generator

from dify_plugin import OAICompatLargeLanguageModel
from dify_plugin.entities.model.llm import LLMResult
from dify_plugin.entities.model.message import PromptMessage, PromptMessageTool

from models.clod_common import with_clod_endpoint


class ClodLargeLanguageModel(OAICompatLargeLanguageModel):
    """CLoD chat models over the OpenAI-compatible /v1/chat/completions endpoint."""

    @staticmethod
    def _prepare(credentials: dict) -> dict:
        creds = with_clod_endpoint(credentials)
        creds["mode"] = "chat"
        creds["function_calling_type"] = "tool_call"
        creds["stream_function_calling"] = "supported"
        # Reasoning models can spend a tiny budget entirely on reasoning.
        creds["validate_credentials_max_tokens"] = 64
        return creds

    def _invoke(
        self,
        model: str,
        credentials: dict,
        prompt_messages: list[PromptMessage],
        model_parameters: dict,
        tools: list[PromptMessageTool] | None = None,
        stop: list[str] | None = None,
        stream: bool = True,
        user: str | None = None,
    ) -> LLMResult | Generator:
        return super()._invoke(
            model=model,
            credentials=self._prepare(credentials),
            prompt_messages=prompt_messages,
            model_parameters=model_parameters,
            tools=tools,
            stop=stop,
            stream=stream,
            user=user,
        )

    def validate_credentials(self, model: str, credentials: dict) -> None:
        super().validate_credentials(model, self._prepare(credentials))
