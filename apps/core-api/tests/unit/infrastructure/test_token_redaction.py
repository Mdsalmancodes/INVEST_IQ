"""Unit tests for JWT / token redaction in logging filters."""

from __future__ import annotations

import logging

from src.infrastructure.logging.token_redaction import (
    JwtRedactionFilter,
    redact_sensitive_tokens,
)

SAMPLE_JWT = (
    "eyJhbGciOiJIUzI1NiIsImtpZCI6ImRlZmF1bHQiLCJ0eXAiOiJKV1QifQ."
    "eyJzdWIiOiJlNzNlMWJlZC0zYjI1LTQ3NDItOWJiYS0xMDlkZjk4Nzk4NDAiLCJyb2xlIjoiYWRtaW4ifQ."
    "signature_value_12345"
)


class TestJwtRedaction:
    def test_redacts_query_string_token_and_raw_jwt(self) -> None:
        raw = f'WebSocket /api/v1/realtime/ws?token={SAMPLE_JWT} [accepted]'
        redacted = redact_sensitive_tokens(raw)
        assert SAMPLE_JWT not in redacted
        assert "eyJ" not in redacted
        assert "token=[REDACTED]" in redacted

    def test_redacts_bearer_header_token(self) -> None:
        raw = f"Authorization: Bearer {SAMPLE_JWT}"
        redacted = redact_sensitive_tokens(raw)
        assert SAMPLE_JWT not in redacted
        assert "Bearer [REDACTED]" in redacted

    def test_filter_sanitizes_uvicorn_percent_format_args(self) -> None:
        flt = JwtRedactionFilter()
        record = logging.LogRecord(
            name="uvicorn.access",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg='%s - "%s %s" %s',
            args=("('172.18.0.1', 51548)", "WebSocket", f"/api/v1/realtime/ws?token={SAMPLE_JWT}", "[accepted]"),
            exc_info=None,
        )
        assert flt.filter(record) is True
        formatted = record.getMessage()
        assert SAMPLE_JWT not in formatted
        assert "eyJ" not in formatted
        assert "/api/v1/realtime/ws?token=[REDACTED]" in formatted

