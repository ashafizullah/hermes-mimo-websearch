"""MiMo web search plugin — user plugin, adapted from web-deepseek.

``provider.py`` holds the provider class, ``__init__.py::register(ctx)``
registers an instance with the plugin context (same layout as
``plugins/web/brave_free/``).
"""

from __future__ import annotations

from .provider import MiMoWebSearchProvider


def register(ctx) -> None:
    """Register the MiMo Web Search provider with the plugin context."""
    ctx.register_web_search_provider(MiMoWebSearchProvider())
