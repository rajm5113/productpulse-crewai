"""LLM configuration for ProductPulse.

Default backend is **Gemini primary with an automatic Groq fallback**: each agent LLM
tries Gemini first and, if Gemini returns a rate/quota limit (or other limit error),
transparently retries the call on Groq - so the pipeline runs smoothly without errors.

Keys are read from the environment / .env (``GEMINI_API_KEY``, ``GROQ_API_KEY``).
Models are overridable via env:
  ANALYST_MODEL / WRITER_MODEL                 (primary models)
  ANALYST_FALLBACK_MODEL / WRITER_FALLBACK_MODEL (fallback models)
If a model's provider key is missing, the fallback is promoted to primary automatically.
"""

from __future__ import annotations

import logging
import os

from crewai import LLM
from dotenv import load_dotenv

load_dotenv()  # load .env if present (no-op when absent)

_log = logging.getLogger("productpulse")


def _disable_groq_incompatible_cache_breakpoint() -> None:
    """Work around a CrewAI 1.14 + Groq incompatibility.

    CrewAI marks an Anthropic-style prompt-cache breakpoint on messages. The LiteLLM
    path (Groq) does not strip it, so Groq rejects the request with
    "property 'cache_breakpoint' is unsupported". Neutralizing the marker is harmless
    for every provider (Groq caches implicitly; Gemini ignores it).
    """
    try:
        import crewai.llms.cache as _cache

        _cache.mark_cache_breakpoint = lambda message: {**message}
    except Exception:  # noqa: BLE001 - if the internal API moves, fail open
        pass


_disable_groq_incompatible_cache_breakpoint()


def _configure_litellm() -> None:
    """Retry transient 429s with backoff and drop provider-unsupported params (Groq path)."""
    try:
        import litellm

        litellm.num_retries = 3
        litellm.drop_params = True
    except Exception:  # noqa: BLE001
        pass


_configure_litellm()

# Model strategy (primary = Gemini, fallback = Groq), chosen per task:
#   Reasoning tier  -> analysis/research/critique agents: capable models.
#   Writing tier    -> the report writer: lighter/faster model (fluent assembly, not deep reasoning).
DEFAULT_ANALYST_MODEL = "gemini/gemini-2.5-flash"        # reasoning tier (primary)
DEFAULT_WRITER_MODEL = "gemini/gemini-2.5-flash-lite"    # writing tier  (primary) - lighter/faster
DEFAULT_ANALYST_FALLBACK = "groq/llama-3.3-70b-versatile"  # reasoning tier (fallback) - 70B
DEFAULT_WRITER_FALLBACK = "groq/llama-3.1-8b-instant"      # writing tier  (fallback) - fast 8B

RATE_LIMIT_HELP = (
    "The LLM provider rejected the request with a rate/quota limit and no working fallback was "
    "available. Output was NOT degraded. To finish a full run, raise your provider limits (e.g. a "
    "higher-limit Gemini key, or upgrade Groq to Dev tier), or set ANALYST_MODEL / WRITER_MODEL / "
    "ANALYST_FALLBACK_MODEL / WRITER_FALLBACK_MODEL in .env, then re-run."
)

_LIMIT_KEYS = (
    # rate / quota limits
    "rate_limit", "rate limit", "tokens per minute", "ratelimiterror",
    "quota", "resource_exhausted", "resource exhausted", "429", "too many requests",
    # transient provider overload (also worth failing over)
    "503", "unavailable", "overloaded", "high demand",
)


def is_rate_limit_error(exc: BaseException) -> bool:
    """True if an exception is a provider rate/quota limit OR a transient overload (503/unavailable).

    Used to decide when to fail over from the primary model to the fallback model.
    """
    s = str(exc).lower()
    return any(k in s for k in _LIMIT_KEYS)


def _plain_messages(messages):
    """Make a message history safe to send to a *different* provider (cross-provider fallback).

    The primary provider (Gemini) leaves provider-specific tool-call structure in the history
    (``role:tool`` results, ``Part`` objects, assistant tool-call stubs). Another provider (Groq)
    rejects those (missing ``tool_call_id`` etc.). So for the fallback we keep only the stable
    ``system``/``user`` turns and any plain-text assistant turns, dropping the orphaned tool-call
    exchange. The fallback model answers fresh from that clean conversation.
    """
    if isinstance(messages, str):
        return messages
    out = []
    for m in messages:
        if not isinstance(m, dict):
            out.append({"role": "user", "content": str(m)})
            continue
        role = m.get("role", "user")
        if role == "tool":  # tool results need tool_call_id linkage the new provider lacks
            continue
        content = m.get("content")
        content = content if isinstance(content, str) else ("" if content is None else str(content))
        if role == "assistant" and not content.strip():  # drop pure tool-call stub turns
            continue
        out.append({"role": role, "content": content})
    if not any(m["role"] == "user" for m in out):
        out.append({"role": "user", "content": "Continue based on the above."})
    return out


def _wrap_with_fallback(primary: LLM, fallback_model: str | None, temperature: float) -> LLM:
    """Override the instance's ``call`` so a primary-model limit transparently retries on the fallback.

    CrewAI's ``LLM(...)`` returns a provider-specific instance (not cleanly subclassable), so we wrap the
    bound ``call`` on the instance via ``object.__setattr__``. Messages are sanitized before the fallback
    so cross-provider handoff (Gemini -> Groq) does not choke on provider-specific objects.
    """
    if not fallback_model:
        return primary
    original_call = primary.call

    def call_with_fallback(messages, *args, **kwargs):
        try:
            return original_call(messages, *args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            if is_rate_limit_error(exc):
                _log.warning("Primary LLM '%s' limited; falling back to '%s'.", primary.model, fallback_model)
                return LLM(model=fallback_model, temperature=temperature).call(_plain_messages(messages), *args, **kwargs)
            raise

    object.__setattr__(primary, "call", call_with_fallback)
    return primary


def _has_key(model: str) -> bool:
    if model.startswith("gemini/"):
        return gemini_api_key_present()
    if model.startswith("groq/"):
        return groq_api_key_present()
    return True  # other providers: assume configured


def _resolve(primary: str, fallback: str | None) -> tuple[str, str | None]:
    """Promote fallback to primary if the primary's key is missing; drop an unusable fallback."""
    if not _has_key(primary) and fallback and _has_key(fallback):
        return fallback, None
    if fallback and (fallback == primary or not _has_key(fallback)):
        fallback = None
    return primary, fallback


def analyst_model_name() -> str:
    return os.getenv("ANALYST_MODEL", DEFAULT_ANALYST_MODEL)


def writer_model_name() -> str:
    return os.getenv("WRITER_MODEL", DEFAULT_WRITER_MODEL)


def analyst_fallback_name() -> str:
    return os.getenv("ANALYST_FALLBACK_MODEL", DEFAULT_ANALYST_FALLBACK)


def writer_fallback_name() -> str:
    return os.getenv("WRITER_FALLBACK_MODEL", DEFAULT_WRITER_FALLBACK)


def get_analyst_llm(temperature: float = 0.3) -> LLM:
    """LLM for the research/analysis agents and the Critic (Gemini primary, Groq fallback)."""
    primary, fb = _resolve(analyst_model_name(), analyst_fallback_name())
    return _wrap_with_fallback(LLM(model=primary, temperature=temperature), fb, temperature)


def get_writer_llm(temperature: float = 0.4) -> LLM:
    """Lighter LLM for the report/formatting agent (Gemini primary, Groq fallback)."""
    primary, fb = _resolve(writer_model_name(), writer_fallback_name())
    return _wrap_with_fallback(LLM(model=primary, temperature=temperature), fb, temperature)


def gemini_api_key_present() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def groq_api_key_present() -> bool:
    return bool(os.getenv("GROQ_API_KEY", "").strip())


def serper_api_key_present() -> bool:
    return bool(os.getenv("SERPER_API_KEY", "").strip())
