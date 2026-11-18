"""Unit tests for centralized email origin validation and SMTPEmailService."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from pydantic import SecretStr, ValidationError

from src.config import Settings
from src.infrastructure.email.smtp_email_service import SMTPEmailService


def _make_settings(**overrides: object) -> Settings:
    base: dict[str, object] = {
        "database_url": "postgresql+asyncpg://postgres:postgres@localhost:5432/investiq",
        "redis_cache_url": "redis://localhost:6379/0",
        "redis_broker_url": "redis://localhost:6379/1",
        "redis_session_url": "redis://localhost:6379/2",
        "jwt_secret": SecretStr("a" * 32),
        "internal_service_token": SecretStr("b" * 32),
        "email_provider": "smtp",
        "smtp_host": "smtp.gmail.com",
        "smtp_port": 587,
        "smtp_username": "investiq2027@gmail.com",
        "smtp_password": SecretStr("app-password-placeholder"),
        "smtp_from_email": "investiq2027@gmail.com",
        "smtp_from_name": "INVEST IQ",
        "frontend_url": "http://localhost:3000",
        "public_frontend_url": None,
    }
    base.update(overrides)
    return Settings(**base)  # type: ignore[arg-type]


class TestEmailOriginValidation:
    def test_defaults_to_localhost_frontend_url_when_public_unset(self) -> None:
        settings = _make_settings(public_frontend_url=None)
        assert settings.email_base_url == "http://localhost:3000"

    def test_blank_public_frontend_url_falls_back_to_localhost(self) -> None:
        settings = _make_settings(public_frontend_url="   ")
        assert settings.public_frontend_url is None
        assert settings.email_base_url == "http://localhost:3000"

    def test_public_https_origin_overrides_localhost_and_strips_trailing_slash(self) -> None:
        settings = _make_settings(
            public_frontend_url="https://demo-example.trycloudflare.com/"
        )
        assert settings.email_base_url == "https://demo-example.trycloudflare.com"

    def test_rejects_http_for_public_origin(self) -> None:
        with pytest.raises(ValidationError, match="https://"):
            _make_settings(public_frontend_url="http://demo-example.trycloudflare.com")

    def test_rejects_path_or_query_in_public_origin(self) -> None:
        with pytest.raises(ValidationError, match="origin only"):
            _make_settings(public_frontend_url="https://demo-example.trycloudflare.com/evil")

    def test_rejects_embedded_credentials_in_public_origin(self) -> None:
        with pytest.raises(ValidationError, match="embedded credentials"):
            _make_settings(public_frontend_url="https://user:pass@demo-example.trycloudflare.com")


class TestSMTPEmailServiceLinksAndHeaders:
    async def test_verification_email_uses_public_https_origin_templates_and_headers(self) -> None:
        settings = _make_settings(
            public_frontend_url="https://demo-example.trycloudflare.com"
        )
        svc = SMTPEmailService(settings)
        captured: dict[str, object] = {}

        async def fake_send(message, **kwargs):  # type: ignore[no-untyped-def]
            captured["message"] = message
            captured["kwargs"] = kwargs
            return {}, "2.0.0 OK test-gsmtp"

        with patch("src.infrastructure.email.smtp_email_service.aiosmtplib.send", new=AsyncMock(side_effect=fake_send)):
            ok = await svc.send_verification_email("qa@investiq.local", "tok_verify_123")

        assert ok is True
        msg = captured["message"]
        parts = {part.get_content_type(): part.get_content() for part in msg.iter_parts()}  # type: ignore[union-attr]
        assert "text/plain" in parts and "text/html" in parts
        expected_url = "https://demo-example.trycloudflare.com/verify-email?token=tok_verify_123"
        assert expected_url in parts["text/plain"]
        assert expected_url in parts["text/html"]
        assert "localhost:3000" not in parts["text/plain"]
        assert "localhost:3000" not in parts["text/html"]
        assert "@gmail.com>" in msg["Message-ID"]  # type: ignore[index]
        assert ".local" not in msg["Message-ID"]  # type: ignore[index]
        assert msg["Auto-Submitted"] == "auto-generated"  # type: ignore[index]
        assert msg["Reply-To"] == msg["From"]  # type: ignore[index]
        assert msg.is_multipart()  # type: ignore[union-attr]

    async def test_password_reset_email_uses_public_https_origin(self) -> None:
        settings = _make_settings(
            public_frontend_url="https://demo-example.trycloudflare.com"
        )
        svc = SMTPEmailService(settings)
        captured: dict[str, object] = {}

        async def fake_send(message, **kwargs):  # type: ignore[no-untyped-def]
            captured["message"] = message
            return {}, "2.0.0 OK test-gsmtp"

        with patch("src.infrastructure.email.smtp_email_service.aiosmtplib.send", new=AsyncMock(side_effect=fake_send)):
            ok = await svc.send_password_reset_email("qa@investiq.local", "tok_reset_456")

        assert ok is True
        msg = captured["message"]
        parts = {part.get_content_type(): part.get_content() for part in msg.iter_parts()}  # type: ignore[union-attr]
        expected_url = "https://demo-example.trycloudflare.com/reset-password?token=tok_reset_456"
        assert expected_url in parts["text/plain"]
        assert expected_url in parts["text/html"]
        assert "localhost:3000" not in parts["text/plain"]
        assert "localhost:3000" not in parts["text/html"]

