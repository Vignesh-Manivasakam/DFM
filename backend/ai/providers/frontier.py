"""
Frontier AI provider supporting direct OpenAI and Anthropic HTTP APIs.
"""

import logging
import time

import httpx
from django.conf import settings

from ai.providers.base import AIProviderError, AIResult
from ai.providers.http_client import (
    coerce_image_to_base64,
    execute_json_with_retry,
    post_openai_chat_completion,
    post_openai_embeddings,
)

logger = logging.getLogger("ai.providers")


class FrontierProvider:
    """
    Direct HTTP integration for frontier models (OpenAI / Anthropic).
    """

    def _get_api_key(self) -> str:
        raw_key = getattr(settings, "LLM_FRONTIER_API_KEY", "")
        key = raw_key.strip() if isinstance(raw_key, str) else ""
        if not key:
            raise AIProviderError("AI provider is not configured.")
        return key

    def _get_model(self, has_images: bool) -> str:
        if has_images:
            val = getattr(settings, "LLM_FRONTIER_VISION_MODEL", None) or "gpt-4o"
        else:
            val = getattr(settings, "LLM_FRONTIER_MODEL", None) or "gpt-4o"
        return str(val).strip() if val else "gpt-4o"

    def _call_anthropic(
        self,
        *,
        system: str,
        prompt: str,
        images: list[bytes | str] | None,
        feature: str,
    ) -> AIResult:
        api_key = self._get_api_key()
        raw_base_url = (
            getattr(settings, "LLM_FRONTIER_BASE_URL", None) or "https://api.anthropic.com/v1"
        )
        base_url = str(raw_base_url).rstrip("/")
        url = f"{base_url}/messages"
        model = self._get_model(bool(images))

        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        if images:
            content_blocks: list[dict] = []
            for img in images:
                b64_img = coerce_image_to_base64(img)
                content_blocks.append(
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": b64_img,
                        },
                    }
                )
            content_blocks.append({"type": "text", "text": prompt})
            messages = [{"role": "user", "content": content_blocks}]
        else:
            messages = [{"role": "user", "content": prompt}]

        payload: dict = {
            "model": model,
            "messages": messages,
            "max_tokens": 4096,
        }
        if system:
            payload["system"] = system

        if getattr(settings, "AI_LOG_PROMPTS", False):
            img_info = f"{len(images)} image(s)" if images else "none"
            logger.debug(
                "Anthropic Request [%s]: model=%s images=%s system=%r prompt=%r",
                feature,
                model,
                img_info,
                system,
                prompt,
            )

        t0 = time.perf_counter()
        try:
            with httpx.Client(timeout=180.0) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise AIProviderError("The AI service request timed out.") from exc
        except httpx.HTTPStatusError as exc:
            raise AIProviderError(
                f"AI provider request failed with status {exc.response.status_code}."
            ) from exc
        except httpx.RequestError as exc:
            raise AIProviderError("The AI service is temporarily unavailable.") from exc
        duration_ms = int((time.perf_counter() - t0) * 1000)

        try:
            body = response.json()
            if not isinstance(body, dict):
                raise AIProviderError("The AI response could not be read.")
            blocks = body.get("content")
            if not isinstance(blocks, list):
                blocks = []
            text_parts: list[str] = []
            for b in blocks:
                if isinstance(b, dict) and b.get("type") == "text":
                    val = b.get("text")
                    if isinstance(val, str):
                        text_parts.append(val)
            raw_text = "".join(text_parts)

            usage = body.get("usage")
            if not isinstance(usage, dict):
                usage = {}
            tokens_in = usage.get("input_tokens")
            tokens_in = tokens_in if isinstance(tokens_in, int) else 0
            tokens_out = usage.get("output_tokens")
            tokens_out = tokens_out if isinstance(tokens_out, int) else 0
            resp_model = body.get("model") or model
            if not isinstance(resp_model, str):
                resp_model = str(resp_model or model)
        except AIProviderError:
            raise
        except Exception as exc:
            raise AIProviderError("The AI response could not be read.") from exc

        if getattr(settings, "AI_LOG_PROMPTS", False):
            logger.debug(
                "Anthropic Response [%s]: model=%s in=%d out=%d ms=%d text=%r",
                feature,
                resp_model,
                tokens_in,
                tokens_out,
                duration_ms,
                raw_text,
            )

        return AIResult(
            text=raw_text,
            data=None,
            model=resp_model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            duration_ms=duration_ms,
        )

    def _call_raw(
        self,
        system: str,
        prompt: str,
        images: list[bytes | str] | None,
        feature: str,
    ) -> AIResult:
        raw_style = getattr(settings, "LLM_FRONTIER_API_STYLE", "openai")
        api_style = str(raw_style or "openai").strip().lower()
        if api_style == "anthropic":
            return self._call_anthropic(
                system=system, prompt=prompt, images=images, feature=feature
            )

        api_key = self._get_api_key()
        raw_base_url = (
            getattr(settings, "LLM_FRONTIER_BASE_URL", None) or "https://api.openai.com/v1"
        )
        base_url = str(raw_base_url).rstrip("/")
        model = self._get_model(bool(images))
        return post_openai_chat_completion(
            base_url=base_url,
            api_key=api_key,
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
        images: list[bytes | str] | None = None,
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
        images: list[bytes | str] | None = None,
        feature: str,
    ) -> AIResult:
        return self._call_raw(system=system, prompt=prompt, images=images, feature=feature)

    def embed(
        self,
        *,
        texts: list[str],
        feature: str,
    ) -> list[list[float]]:
        raw_style = getattr(settings, "LLM_FRONTIER_API_STYLE", "openai")
        api_style = str(raw_style or "openai").strip().lower()
        if api_style == "anthropic":
            raise AIProviderError(
                "Anthropic provider does not support embeddings. "
                "Use local Ollama or OpenAI for embeddings."
            )
        api_key = self._get_api_key()
        raw_base_url = (
            getattr(settings, "LLM_FRONTIER_BASE_URL", None) or "https://api.openai.com/v1"
        )
        base_url = str(raw_base_url).rstrip("/")
        raw_model = getattr(settings, "LLM_FRONTIER_EMBED_MODEL", None)
        model = (
            str(raw_model).strip()
            if raw_model and str(raw_model).strip()
            else "text-embedding-3-large"
        )
        return post_openai_embeddings(
            base_url=base_url,
            api_key=api_key,
            model=model,
            texts=texts,
            timeout=180.0,
        )


FrontierAIProvider = FrontierProvider
