"""
Neutral AI provider interfaces, result structures, and user-safe exceptions.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class AIResult:
    """
    Standard result returned by AI provider completion calls.

    Attributes:
        text: Raw text output from the provider.
        data: Parsed JSON structure for complete_json calls, or None for complete_text.
        model: Identifier of the model that served the request.
        tokens_in: Number of input/prompt tokens consumed.
        tokens_out: Number of generated/completion tokens produced.
        duration_ms: Total latency of the call in milliseconds.
    """

    text: str
    data: dict | list | None
    model: str
    tokens_in: int
    tokens_out: int
    duration_ms: int


class AIProviderError(Exception):
    """
    User-safe exception raised when an AI operation fails.

    The exception message MUST be safe to display directly to end users.
    Internal details such as API keys or raw byte payloads must NEVER be included.
    """


@runtime_checkable
class AIProvider(Protocol):
    """
    Provider-neutral interface for AI operations.

    Implementations include FakeProvider (offline testing), FrontierProvider
    (direct OpenAI/Anthropic API integration), and LocalProvider (Ollama).
    """

    def complete_json(
        self,
        *,
        system: str,
        prompt: str,
        schema: dict,
        images: list[bytes] | None = None,
        feature: str,
    ) -> AIResult:
        """
        Generate a structured JSON completion conforming to the given schema.

        Validates the output against schema. On parse/validation failure,
        retries once with the error appended, then raises AIProviderError.
        """
        ...

    def complete_text(
        self,
        *,
        system: str,
        prompt: str,
        images: list[bytes] | None = None,
        feature: str,
    ) -> AIResult:
        """
        Generate an unstructured text completion.
        """
        ...

    def embed(
        self,
        *,
        texts: list[str],
        feature: str,
    ) -> list[list[float]]:
        """
        Generate dense vector embeddings for an input batch of texts.
        """
        ...
