"""MiMo Web Search — user plugin, adapted from web-deepseek.

Routes ``web_search`` tool calls through Xiaomi MiMo's native server-side
``web_search`` tool on the Chat Completions API. MiMo runs the searching
server-side and returns results as ``annotations`` in the response message.

Reference: https://mimo.mi.com/docs/en-US/api/chat/openai-api

Config keys this provider responds to::

    web:
      search_backend: "mimo"          # explicit per-capability
      backend: "mimo"                 # shared fallback

Optional knobs (under ``web.mimo`` in ``config.yaml``)::

    web:
      mimo:
        model: "mimo-v2.5-pro"       # default model
        base_url: "https://api.xiaomimimo.com/v1"  # default base URL
        timeout: 90                   # seconds (default 90)

Auth: reads ``XIAOMI_API_KEY`` (or ``MIMO_API_KEY``) via the config-aware env
lookup (:func:`agent.web_search_provider.get_provider_env`), so a key stored
in ``~/.hermes/.env`` is picked up without being exported to the process env.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

from agent.web_search_provider import WebSearchProvider, get_provider_env

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "mimo-v2.5-pro"
DEFAULT_BASE_URL = "https://api.xiaomimimo.com/v1"
DEFAULT_TIMEOUT = 90


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


def _load_mimo_web_config() -> Dict[str, Any]:
    """Read ``web.mimo`` from config.yaml (returns {} on miss)."""
    try:
        from hermes_cli.config import load_config

        cfg = load_config()
        web_section = cfg.get("web") if isinstance(cfg, dict) else None
        mimo_section = web_section.get("mimo") if isinstance(web_section, dict) else None
        return mimo_section if isinstance(mimo_section, dict) else {}
    except Exception as exc:  # noqa: BLE001
        logger.debug("Could not load web.mimo config: %s", exc)
        return {}


# ---------------------------------------------------------------------------
# Provider
# ---------------------------------------------------------------------------


class MiMoWebSearchProvider(WebSearchProvider):
    """Search-only provider backed by MiMo's native Web Search tool.

    Sends a structured prompt to MiMo with a ``web_search`` function tool
    enabled and asks it to return the top *limit* results as JSON. Falls back
    to the message annotations if the model ignores the JSON schema instruction.

    No extract capability — pair with Tavily / Firecrawl / Exa for
    ``web_extract`` if you need page content.

    Trust model
    -----------
    Same caveat as other LLM-backed search: MiMo decides which URLs to
    surface and generates titles/descriptions itself, so callers that pipe
    untrusted text directly into ``web_search`` should treat returned URLs
    as model-generated links — validate before fetching.
    """

    @property
    def name(self) -> str:
        return "mimo"

    @property
    def display_name(self) -> str:
        return "MiMo Web Search (V2.5 Pro)"

    def is_available(self) -> bool:
        """Cheap availability probe — checks for XIAOMI_API_KEY or MIMO_API_KEY."""
        return bool(get_provider_env("XIAOMI_API_KEY") or get_provider_env("MIMO_API_KEY"))

    def supports_search(self) -> bool:
        return True

    def supports_extract(self) -> bool:
        return False

    # -- Search -----------------------------------------------------------

    def search(self, query: str, limit: int = 5) -> Dict[str, Any]:
        """Execute a MiMo-backed web search.

        Returns ``{"success": True, "data": {"web": [{title, url, description, position}, ...]}}``
        on success, ``{"success": False, "error": str}`` on failure.
        """
        try:
            from tools.interrupt import is_interrupted

            if is_interrupted():
                return {"success": False, "error": "Interrupted"}
        except Exception:  # noqa: BLE001 — interrupt module is best-effort
            pass

        api_key = get_provider_env("MIMO_API_KEY") or get_provider_env("XIAOMI_API_KEY")
        if not api_key:
            return {
                "success": False,
                "error": (
                    "MIMO_API_KEY (or XIAOMI_API_KEY) environment variable not set. "
                    "Get your API key at https://mimo.mi.com"
                ),
            }

        # Clamp limit to the same range the caller (web_search_tool) accepts.
        try:
            limit = int(limit)
        except (TypeError, ValueError):
            limit = 5
        limit = max(1, min(limit, 100))

        cfg = _load_mimo_web_config()
        model = cfg.get("model") if isinstance(cfg.get("model"), str) else DEFAULT_MODEL
        model = model.strip() or DEFAULT_MODEL
        base_url = cfg.get("base_url") if isinstance(cfg.get("base_url"), str) else DEFAULT_BASE_URL
        base_url = base_url.strip().rstrip("/") or DEFAULT_BASE_URL

        # Check if using MIMO_API_KEY (regular) vs XIAOMI_API_KEY (token plan)
        # Regular keys should use default base URL, not token plan URL
        import os
        mimo_key = get_provider_env("MIMO_API_KEY")
        if mimo_key:
            # Regular API key — use default base URL unless overridden in config
            if not cfg.get("base_url"):
                base_url = DEFAULT_BASE_URL
        else:
            # Token plan key — check env var for base_url
            env_base_url = os.environ.get("XIAOMI_BASE_URL") or os.environ.get("MIMO_BASE_URL")
            if env_base_url and not cfg.get("base_url"):
                base_url = env_base_url.strip().rstrip("/")

        try:
            timeout = float(cfg.get("timeout", DEFAULT_TIMEOUT))
        except (TypeError, ValueError):
            timeout = DEFAULT_TIMEOUT

        # MiMo uses built-in web_search tool (server-side search)
        # Similar to DeepSeek's approach
        payload: Dict[str, Any] = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": self._build_prompt(query, limit),
                }
            ],
            "tools": [{"type": "web_search"}],
            "tool_choice": "auto",
            "max_completion_tokens": 4096,
        }

        headers = {
            "api-key": api_key,
            "Content-Type": "application/json",
        }

        try:
            import httpx
        except ImportError:
            return {
                "success": False,
                "error": "httpx is not installed (required for MiMo web search)",
            }

        logger.info(
            "MiMo web search via %s: '%s' (limit=%d, model=%s)",
            base_url, query, limit, model,
        )

        try:
            resp = httpx.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=timeout,
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code if exc.response is not None else 0
            body = ""
            try:
                body = exc.response.text[:300] if exc.response is not None else ""
            except Exception:  # noqa: BLE001
                body = ""
            logger.warning("MiMo web search HTTP %d: %s", status, body)
            return {
                "success": False,
                "error": f"MiMo web search returned HTTP {status}: {body}".rstrip(),
            }
        except httpx.RequestError as exc:
            logger.warning("MiMo web search request error: %s", exc)
            return {"success": False, "error": f"Could not reach MiMo: {exc}"}

        try:
            data = resp.json()
        except Exception as exc:  # noqa: BLE001
            logger.warning("MiMo web search bad JSON: %s", exc)
            return {
                "success": False,
                "error": "Could not parse MiMo API reply as JSON",
            }

        # MiMo's API sometimes returns HTTP 200 with an error envelope.
        api_error = data.get("error") if isinstance(data, dict) else None
        if isinstance(api_error, dict):
            err_msg = (
                api_error.get("message")
                or api_error.get("code")
                or "unknown error"
            )
            logger.warning("MiMo web search returned error envelope: %s", err_msg)
            return {"success": False, "error": f"MiMo returned an error: {err_msg}"}

        web_results = self._extract_results(data, limit=limit)
        logger.info("MiMo web search extracted %d results from response", len(web_results))
        if not web_results:
            # Log response structure for debugging
            choices = data.get("choices", [])
            if choices:
                msg = choices[0].get("message", {})
                logger.info("MiMo response message keys: %s", list(msg.keys()))
                logger.info("MiMo annotations count: %d", len(msg.get("annotations", [])))
                logger.info("MiMo content length: %d", len(msg.get("content", "")))
            return {"success": True, "data": {"web": []}}

        return {"success": True, "data": {"web": web_results}}

    # -- Prompt + parsing -------------------------------------------------

    @staticmethod
    def _build_prompt(query: str, limit: int) -> str:
        """Compose the prompt that asks MiMo to act as a search engine."""
        return (
            "Use the web_search tool to find current information for the query below, "
            "then respond with ONLY a single JSON object — no prose, no markdown "
            "fences, no inline citation links — matching this exact schema:\n\n"
            '{"results": [{"title": "string", "url": "string", '
            '"description": "1-2 sentence summary"}]}\n\n'
            f"Return at most {limit} results, ordered by relevance, with absolute "
            'https:// URLs. If no usable results exist, return '
            '{"results": []}.\n\n'
            f"Query: {query}"
        )

    @classmethod
    def _extract_results(
        cls,
        response_data: Dict[str, Any],
        *,
        limit: int,
    ) -> List[Dict[str, Any]]:
        """Pull a ``[{title, url, description, position}, ...]`` list out of a
        Chat Completions API reply.

        Strategy:

        1. Walk ``choices[*].message.content`` and try to parse the first JSON
           object that has a ``results`` list.
        2. If the JSON path fails, fall back to the message annotations
           (``choices[*].message.annotations``) — every annotation carries a URL,
           title, and summary.
        """
        message = cls._get_message(response_data)
        if not message:
            return []

        content = message.get("content", "")
        annotations = message.get("annotations", [])

        # Primary path: parse the JSON object the model was asked for.
        if content:
            parsed = cls._try_parse_json_results(content, limit=limit)
            if parsed:
                return parsed

        # Secondary path: derive results from message annotations.
        if annotations:
            annotation_results = cls._results_from_annotations(
                annotations, limit=limit,
            )
            if annotation_results:
                return annotation_results

        return []

    @staticmethod
    def _get_message(response_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract the first choice's message from a Chat Completions response."""
        choices = response_data.get("choices")
        if not isinstance(choices, list) or not choices:
            return None
        message = choices[0].get("message")
        return message if isinstance(message, dict) else None

    @staticmethod
    def _try_parse_json_results(
        text: str,
        *,
        limit: int,
    ) -> Optional[List[Dict[str, Any]]]:
        """Parse a JSON object with a ``results`` array out of ``text``."""
        import re

        json_block_re = re.compile(r"\{[\s\S]*\}", re.MULTILINE)

        candidates = [text]
        match = json_block_re.search(text)
        if match and match.group(0) != text:
            candidates.append(match.group(0))

        for candidate in candidates:
            try:
                parsed = json.loads(candidate)
            except (json.JSONDecodeError, ValueError):
                continue
            if not isinstance(parsed, dict):
                continue
            results = parsed.get("results")
            if not isinstance(results, list):
                continue
            normalized: List[Dict[str, Any]] = []
            for row in results[:limit]:
                if not isinstance(row, dict):
                    continue
                url = str(row.get("url", "")).strip()
                if not url:
                    continue
                normalized.append(
                    {
                        "title": str(row.get("title", "")).strip(),
                        "url": url,
                        "description": str(row.get("description", "")).strip(),
                        "position": len(normalized) + 1,
                    }
                )
            if normalized:
                return normalized
        return None

    @staticmethod
    def _results_from_annotations(
        annotations: List[Dict[str, Any]],
        *,
        limit: int,
    ) -> List[Dict[str, Any]]:
        """Best-effort fallback when JSON parsing fails.

        MiMo annotations have: url, title, summary, site_name, logo_url, publish_time
        """
        results: List[Dict[str, Any]] = []
        for ann in annotations:
            if not isinstance(ann, dict):
                continue
            url = str(ann.get("url", "")).strip()
            if not url:
                continue
            results.append(
                {
                    "title": str(ann.get("title", "")).strip(),
                    "url": url,
                    "description": str(ann.get("summary", "")).strip(),
                    "position": len(results) + 1,
                }
            )
            if len(results) >= limit:
                break
        return results

    # -- Setup picker -----------------------------------------------------

    def get_setup_schema(self) -> Dict[str, Any]:
        return {
            "name": "MiMo Web Search (V2.5 Pro)",
            "badge": "paid",
            "tag": (
                "Native server-side web search via Xiaomi MiMo's Chat Completions API — "
                "uses the existing MIMO_API_KEY."
            ),
            "env_vars": [
                {
                    "key": "XIAOMI_API_KEY",
                    "prompt": "MiMo / Xiaomi API key",
                    "url": "https://mimo.mi.com",
                },
            ],
        }
