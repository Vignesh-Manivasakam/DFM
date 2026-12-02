"""
Shared HTTP client and JSON validation utilities for frontier and local providers.
"""

import base64
import json
import logging
import time
from collections.abc import Callable
from pathlib import Path

import httpx
import jsonschema
from django.conf import settings

from ai.providers.base import AIProviderError, AIResult

logger = logging.getLogger("ai.providers")


def coerce_image_to_base64(img: bytes | str | Path) -> str:
    """
    Coerce an image input (raw bytes, filesystem path, data URI, or base64 string)
    to a standard base64 ASCII string.

    Raises:
        AIProviderError: If the image cannot be read or is invalid.
    """
    if isinstance(img, bytes):
        return base64.b64encode(img).decode("ascii")

    if isinstance(img, (str, Path)):
        img_str = str(img).strip()

        # 1. Base64 Data URI: "data:image/...;base64,<data>"
        if img_str.startswith("data:image/") and ";base64," in img_str:
            return img_str.split(";base64,", 1)[1].strip()

        # 2. Local filesystem path
        try:
            path = Path(img_str)
            if path.is_file():
                return base64.b64encode(path.read_bytes()).decode("ascii")
        except (OSError, ValueError):
            pass

        # 3. Direct base64 string
        try:
            decoded = base64.b64decode(img_str, validate=True)
            if decoded:
                return base64.b64encode(decoded).decode("ascii")
        except Exception:
            pass

        raise AIProviderError("Invalid image input provided to AI provider.")

    raise AIProviderError(f"Image must be bytes or string, got {type(img).__name__}.")


def clean_and_parse_json(text: str | None, schema: dict) -> dict | list:
    """
    Parse a JSON string (stripping optional markdown fences) and validate against schema.

    Raises:
        json.JSONDecodeError: If content is not valid JSON or text is invalid.
        jsonschema.ValidationError: If parsed JSON does not conform to schema.
    """
    if text is None or not isinstance(text, str):
        raise json.JSONDecodeError("Response text is not a valid JSON string", "", 0)

    cleaned = text.strip()
    if not cleaned:
        raise json.JSONDecodeError("Response text is empty", "", 0)

    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    data = json.loads(cleaned)
    if schema:
        jsonschema.validate(instance=data, schema=schema)
    return data


def execute_json_with_retry(
    *,
    call_fn: Callable[..., AIResult],
    system: str,
    prompt: str,
    schema: dict,
    images: list[bytes | str] | None,
    feature: str,
) -> AIResult:
    """
    Execute complete_json with exactly one retry on JSON decode or schema validation failure.

    Raises:
        AIProviderError: "The AI response could not be read." after two failed attempts.
    """
    res1 = call_fn(system, prompt, images, feature)
    try:
        data1 = clean_and_parse_json(res1.text, schema)
        return AIResult(
            text=res1.text,
            data=data1,
            model=res1.model,
            tokens_in=res1.tokens_in,
            tokens_out=res1.tokens_out,
            duration_ms=res1.duration_ms,
        )
    except (
        json.JSONDecodeError,
        jsonschema.ValidationError,
        AttributeError,
        TypeError,
        ValueError,
    ) as first_err:
        first_error_msg = str(first_err)

    # Retry once with error appended
    retry_prompt = (
        f"{prompt}\n\nThe previous response was invalid: {first_error_msg}. "
        "Please provide a valid JSON response conforming to the requested schema."
    )
    res2 = call_fn(system, retry_prompt, images, feature)
    try:
        data2 = clean_and_parse_json(res2.text, schema)
        return AIResult(
            text=res2.text,
            data=data2,
            model=res2.model,
            tokens_in=res1.tokens_in + res2.tokens_in,
            tokens_out=res1.tokens_out + res2.tokens_out,
            duration_ms=res1.duration_ms + res2.duration_ms,
        )
    except (
        json.JSONDecodeError,
        jsonschema.ValidationError,
        AttributeError,
        TypeError,
        ValueError,
    ) as exc:
        raise AIProviderError("The AI response could not be read.") from exc


def post_openai_chat_completion(
    *,
    base_url: str,
    api_key: str | None,
    model: str,
    system: str,
    prompt: str,
    images: list[bytes | str] | None = None,
    feature: str = "general",
    timeout: float = 180.0,
) -> AIResult:
    """
    Execute a chat completion against an OpenAI-compatible endpoint.
    Used by both FrontierProvider (openai style) and LocalProvider (Ollama).
    """
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    messages: list[dict] = []
    if system:
        messages.append({"role": "system", "content": system})

    if images:
        user_content: list[dict] = [{"type": "text", "text": prompt}]
        for img in images:
            b64_img = coerce_image_to_base64(img)
            user_content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{b64_img}"},
                }
            )
        messages.append({"role": "user", "content": user_content})
    else:
        messages.append({"role": "user", "content": prompt})

    payload = {
        "model": model,
        "messages": messages,
    }

    if getattr(settings, "AI_LOG_PROMPTS", False):
        img_info = f"{len(images)} image(s)" if images else "none"
        logger.debug(
            "AI Request [%s]: model=%s images=%s system=%r prompt=%r",
            feature,
            model,
            img_info,
            system,
            prompt,
        )

    t0 = time.perf_counter()
    try:
        with httpx.Client(timeout=timeout) as client:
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

        choices = body.get("choices")
        if not isinstance(choices, list) or not choices:
            raise AIProviderError("The AI response could not be read.")

        first_choice = choices[0]
        if not isinstance(first_choice, dict):
            raise AIProviderError("The AI response could not be read.")

        message = first_choice.get("message")
        if not isinstance(message, dict):
            message = {}

        raw_content = message.get("content")
        raw_text = raw_content if isinstance(raw_content, str) else ""

        usage = body.get("usage")
        if not isinstance(usage, dict):
            usage = {}

        tokens_in = usage.get("prompt_tokens")
        tokens_in = tokens_in if isinstance(tokens_in, int) else 0

        tokens_out = usage.get("completion_tokens")
        tokens_out = tokens_out if isinstance(tokens_out, int) else 0

        resp_model = body.get("model") or model
        if not isinstance(resp_model, str):
            resp_model = str(resp_model or model)
    except AIProviderError:
        raise
    except (ValueError, KeyError, AttributeError, TypeError) as exc:
        raise AIProviderError("The AI response could not be read.") from exc

    if getattr(settings, "AI_LOG_PROMPTS", False):
        logger.debug(
            "AI Response [%s]: model=%s in=%d out=%d ms=%d text=%r",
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


def post_openai_embeddings(
    *,
    base_url: str,
    api_key: str | None,
    model: str,
    texts: list[str],
    timeout: float = 180.0,
) -> list[list[float]]:
    """
    Generate dense embeddings via an OpenAI-compatible /embeddings endpoint.
    """
    url = f"{base_url.rstrip('/')}/embeddings"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "input": texts,
    }

    try:
        with httpx.Client(timeout=timeout) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
        body = response.json()
        raw_data = body.get("data") if isinstance(body, dict) else []
        if not isinstance(raw_data, list):
            raw_data = []
        data_items = sorted(
            [item for item in raw_data if isinstance(item, dict)],
            key=lambda x: x.get("index", 0),
        )
        return [item.get("embedding", []) for item in data_items]
    except httpx.TimeoutException as exc:
        raise AIProviderError("The AI service request timed out.") from exc
    except httpx.HTTPStatusError as exc:
        raise AIProviderError(
            f"AI provider request failed with status {exc.response.status_code}."
        ) from exc
    except httpx.RequestError as exc:
        raise AIProviderError("The AI service is temporarily unavailable.") from exc
    except Exception as exc:
        raise AIProviderError("Failed to parse embedding response from AI provider.") from exc
