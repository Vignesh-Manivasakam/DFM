"""
AI provider routing and factory for the DFM platform.
"""

import os

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from ai.providers.base import AIProvider, AIProviderError, AIResult
from ai.providers.fake import FakeProvider
from ai.providers.frontier import FrontierProvider
from ai.providers.local import LocalProvider

__all__ = [
    "AIProvider",
    "AIProviderError",
    "AIResult",
    "FakeProvider",
    "FrontierProvider",
    "LocalProvider",
    "get_provider",
]

KNOWN_PROVIDERS = {
    "fake": FakeProvider,
    "frontier": FrontierProvider,
    "local": LocalProvider,
}


def get_provider(feature: str) -> AIProvider:
    """
    Return the configured AIProvider for the requested feature.

    Selection order:
    1. Check `AI_FEATURE_<FEATURE_UPPER>_PROVIDER` setting or env var.
    2. Fall back to `LLM_PROVIDER` setting or env var (default: "fake").

    Raises:
        ImproperlyConfigured: If the selected provider is not one of: 'fake', 'frontier', 'local'.
    """
    feature_upper = feature.upper()
    setting_key = f"AI_FEATURE_{feature_upper}_PROVIDER"

    # 1. Feature-specific override
    provider_name = getattr(settings, setting_key, None)
    if provider_name is None:
        provider_name = os.environ.get(setting_key)

    # 2. Global fallback
    if not provider_name:
        provider_name = getattr(settings, "LLM_PROVIDER", None)
        if provider_name is None:
            provider_name = os.environ.get("LLM_PROVIDER", "fake")

    if isinstance(provider_name, str):
        provider_name = provider_name.strip().lower()

    provider_cls = KNOWN_PROVIDERS.get(provider_name)
    if provider_cls is None:
        raise ImproperlyConfigured(
            f"Unknown AI provider '{provider_name}' configured for feature '{feature}'. "
            f"Must be one of: {', '.join(sorted(KNOWN_PROVIDERS.keys()))}."
        )

    return provider_cls()
