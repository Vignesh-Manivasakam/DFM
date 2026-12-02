"""
Deterministic fake AI provider for offline testing and CI.
"""

import hashlib
import json
import struct
from pathlib import Path

from ai.providers.base import AIProviderError, AIResult

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


class FakeProvider:
    """
    Deterministic offline AI provider reading responses from JSON fixtures.
    """

    def _load_fixture(self, feature: str) -> dict | list:
        fixture_path = FIXTURES_DIR / f"{feature}.json"
        if not fixture_path.is_file():
            raise AIProviderError(f"No fake fixture for feature {feature}")
        try:
            return json.loads(fixture_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise AIProviderError(
                f"Failed to read fake fixture for feature {feature}: {exc}"
            ) from exc

    def complete_json(
        self,
        *,
        system: str,
        prompt: str,
        schema: dict,
        images: list[bytes] | None = None,
        feature: str,
    ) -> AIResult:
        data = self._load_fixture(feature)
        raw_text = json.dumps(data)
        tokens_in = len(prompt) // 4
        tokens_out = len(raw_text) // 4
        return AIResult(
            text=raw_text,
            data=data,
            model="fake",
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            duration_ms=0,
        )

    def complete_text(
        self,
        *,
        system: str,
        prompt: str,
        images: list[bytes] | None = None,
        feature: str,
    ) -> AIResult:
        fixture = self._load_fixture(feature)
        if isinstance(fixture, dict) and "text" in fixture:
            text_val = str(fixture["text"])
        elif isinstance(fixture, dict) and "summary" in fixture:
            text_val = str(fixture["summary"])
        elif isinstance(fixture, str):
            text_val = fixture
        else:
            text_val = json.dumps(fixture)

        tokens_in = len(prompt) // 4
        tokens_out = len(text_val) // 4
        return AIResult(
            text=text_val,
            data=None,
            model="fake",
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            duration_ms=0,
        )

    def embed(
        self,
        *,
        texts: list[str],
        feature: str,
    ) -> list[list[float]]:
        """
        Generate deterministic 8-dimensional float vectors from text SHA-256 hashes.
        """
        results: list[list[float]] = []
        for text in texts:
            digest = hashlib.sha256(text.encode("utf-8")).digest()
            ints = struct.unpack(">8i", digest[:32])
            vector = [round(val / 2147483648.0, 6) for val in ints]
            results.append(vector)
        return results


FakeAIProvider = FakeProvider
