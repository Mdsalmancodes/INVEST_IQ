"""Logging filter that redacts JWTs and auth tokens from all log records.

Defense-in-depth against credential leakage in Uvicorn access logs, WebSocket
handshake logs, and exception messages. Sanitizes both ``record.msg`` and
``record.args`` (because Uvicorn formats access log lines lazily with ``%s``
substitution, passing the raw path+query string inside ``record.args``).
"""

from __future__ import annotations

import logging
import re
from typing import Any

_QUERY_TOKEN_RE = re.compile(
    r"((?:access_|refresh_)?token=)[^&\s\"'<>]+",
    re.IGNORECASE,
)
_BEARER_JWT_RE = re.compile(
    r"(Bearer\s+)[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+",
    re.IGNORECASE,
)
_RAW_JWT_RE = re.compile(
    r"eyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+"
)


def redact_sensitive_tokens(text: str) -> str:
    """Replaces query-parameter tokens, Bearer JWTs, and raw JWT strings."""
    sanitized = _QUERY_TOKEN_RE.sub(r"\1[REDACTED]", text)
    sanitized = _BEARER_JWT_RE.sub(r"\1[REDACTED]", sanitized)
    sanitized = _RAW_JWT_RE.sub("[REDACTED_JWT]", sanitized)
    return sanitized


def _sanitize_arg(value: Any) -> Any:
    if isinstance(value, str):
        return redact_sensitive_tokens(value)
    if isinstance(value, tuple):
        return tuple(_sanitize_arg(item) for item in value)
    if isinstance(value, list):
        return [_sanitize_arg(item) for item in value]
    if isinstance(value, dict):
        return {k: _sanitize_arg(v) for k, v in value.items()}
    return value


class JwtRedactionFilter(logging.Filter):
    """Standard-library logging Filter that strips JWTs before formatting."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_sensitive_tokens(record.msg)
        if record.args:
            record.args = _sanitize_arg(record.args)
        return True


def install_jwt_redaction_filters() -> None:
    """Attaches JwtRedactionFilter idempotently to root and Uvicorn loggers."""
    target_names = ("", "uvicorn", "uvicorn.access", "uvicorn.error", "fastapi")
    for name in target_names:
        target_logger = logging.getLogger(name)
        if not any(isinstance(f, JwtRedactionFilter) for f in target_logger.filters):
            target_logger.addFilter(JwtRedactionFilter())
        for handler in target_logger.handlers:
            if not any(isinstance(f, JwtRedactionFilter) for f in handler.filters):
                handler.addFilter(JwtRedactionFilter())

