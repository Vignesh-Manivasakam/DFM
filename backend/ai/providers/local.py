"""
Local AI provider targeting Ollama's OpenAI-compatible /v1 endpoint.
"""

from django.conf import settings

from ai.providers.base import AIResult
from ai.providers.http_client import (
    execute_json_with_retry,
    post_openai_chat_completion,
    post_openai_embeddings,
)


class LocalProvider:
    """
    Local AI provider connecting to an Ollama daemon.
    """

    def _call_raw(
        self,
        system: str,
        prompt: str,
        images: list[bytes] | None,
        feature: str,
    ) -> AIResult:
        base_url = getattr(settings, "LLM_LOCAL_BASE_URL", "http://localhost:11434/v1")
        model = getattr(settings, "LLM_LOCAL_MODEL", "llama3.1:8b")
        return post_openai_chat_completion(
            base_url=base_url,
            api_key=None,
            model=model,
            system=system,
            prompt=prompt,
            images=images,
            feature=feature,
            timeout=180.0,
        )

    def complete_json(
        self,
        *,
        system: str,
        prompt: str,
        schema: dict,
        images: list[bytes] | None = None,
        feature: str,
    ) -> AIResult:
        return execute_json_with_retry(
            call_fn=self._call_raw,
            system=system,
            prompt=prompt,
            schema=schema,
            images=images,
            feature=feature,
        )

    def complete_text(
        self,
        *,
        system: str,
        prompt: str,
        images: list[bytes] | None = None,
        feature: str,
    ) -> AIResult:
        return self._call_raw(system=system, prompt=prompt, images=images, feature=feature)

    def embed(
        self,
        *,
        texts: list[str],
        feature: str,
    ) -> list[list[float]]:
        base_url = getattr(settings, "LLM_LOCAL_BASE_URL", "http://localhost:11434/v1")
        model = getattr(settings, "LLM_LOCAL_EMBED_MODEL", "nomic-embed-text")
        return post_openai_embeddings(
            base_url=base_url,
            api_key=None,
            model=model,
            texts=texts,
            timeout=180.0,
        )


LocalAIProvider = LocalProvider
