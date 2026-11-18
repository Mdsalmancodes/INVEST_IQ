"""SMTPEmailService — transactional email delivery over authenticated SMTP/STARTTLS.

Generates all account links strictly from the centralized, server-validated
``settings.email_base_url`` (PUBLIC_FRONTEND_URL if configured, otherwise
FRONTEND_URL) — never from user-supplied Host / X-Forwarded-Host headers.

Uses the branded Jinja2 HTML + plaintext templates in ``templates/email/`` and
standard RFC 5322 / RFC 3834 transactional email headers (matching sender-domain
Message-ID, Reply-To, UTC Date, Auto-Submitted, and multipart/alternative).
"""

from __future__ import annotations

from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid
from urllib.parse import urlencode

import aiosmtplib
from observability import get_logger

from src.config import Settings
from src.infrastructure.email.email_templates import (
    render_account_notification_email,
    render_password_reset_email,
    render_verification_email,
)

logger = get_logger(__name__)


def _extract_email_domain(address: str | None) -> str:
    if address and "@" in address:
        domain = address.rsplit("@", 1)[-1].strip().lower()
        if domain and "." in domain and not domain.endswith(".local"):
            return domain
    return "gmail.com"


class SMTPEmailService:
    def __init__(self, settings: Settings) -> None:
        self.host = settings.smtp_host
        self.port = settings.smtp_port
        self.username = settings.smtp_username
        self.password = (
            settings.smtp_password.get_secret_value()
            if settings.smtp_password is not None
            else ""
        )
        self.from_email = settings.smtp_from_email or settings.email_from
        self.from_name = settings.smtp_from_name or settings.email_from_name or "INVEST IQ"
        self.base_url = settings.email_base_url
        self._msgid_domain = _extract_email_domain(self.from_email)

    def build_action_url(self, path: str, query_params: dict[str, str] | None = None) -> str:
        """Builds an absolute link from the validated server-configured origin."""
        normalized_path = path if path.startswith("/") else f"/{path}"
        url = f"{self.base_url}{normalized_path}"
        if query_params:
            return f"{url}?{urlencode(query_params)}"
        return url

    async def send_verification_email(self, to_email: str, token: str) -> bool:
        try:
            verify_url = self.build_action_url("/verify-email", {"token": token})
            subject = "Verify your INVEST IQ email address"
            html_body, text_body = render_verification_email(verify_url)

            if not text_body:
                text_body = (
                    "Welcome to INVEST IQ.\n\n"
                    "Please verify your email address using the single-use link below "
                    "(valid for 24 hours):\n"
                    f"{verify_url}\n\n"
                    "If you did not create an INVEST IQ account, you can safely ignore this email."
                )
            if not html_body:
                html_body = (
                    "<p>Welcome to <strong>INVEST IQ</strong>.</p>"
                    "<p>Please verify your email address (link valid for 24 hours):</p>"
                    f'<p><a href="{verify_url}">Verify Email Address</a></p>'
                    f"<p>{verify_url}</p>"
                )

            smtp_response = await self._send_email(to_email, subject, text_body, html_body)
            logger.info(
                "email.verification.sent",
                provider="smtp",
                recipient=to_email,
                link_origin=self.base_url,
                smtp_response=smtp_response,
            )
            return True

        except Exception as exc:
            logger.error(
                "email.verification.failed",
                provider="smtp",
                recipient=to_email,
                link_origin=self.base_url,
                error=type(exc).__name__,
                detail=str(exc),
            )
            return False

    async def send_password_reset_email(self, to_email: str, token: str) -> bool:
        try:
            reset_url = self.build_action_url("/reset-password", {"token": token})
            subject = "Reset your INVEST IQ password"
            html_body, text_body = render_password_reset_email(reset_url)

            if not text_body:
                text_body = (
                    "We received a request to reset the password for your INVEST IQ account.\n\n"
                    "Use the single-use link below to choose a new password (valid for 1 hour):\n"
                    f"{reset_url}\n\n"
                    "If you did not request a password reset, you can safely ignore this email."
                )
            if not html_body:
                html_body = (
                    "<p>A password reset was requested for your <strong>INVEST IQ</strong> account.</p>"
                    "<p>Use the single-use link below to set a new password (valid for 1 hour):</p>"
                    f'<p><a href="{reset_url}">Reset Password</a></p>'
                    f"<p>{reset_url}</p>"
                )

            smtp_response = await self._send_email(to_email, subject, text_body, html_body)
            logger.info(
                "email.password_reset.sent",
                provider="smtp",
                recipient=to_email,
                link_origin=self.base_url,
                smtp_response=smtp_response,
            )
            return True

        except Exception as exc:
            logger.error(
                "email.password_reset.failed",
                provider="smtp",
                recipient=to_email,
                link_origin=self.base_url,
                error=type(exc).__name__,
                detail=str(exc),
            )
            return False

    async def send_account_notification_email(
        self, to_email: str, title: str, message: str, action_path: str = "/dashboard"
    ) -> bool:
        try:
            action_url = self.build_action_url(action_path)
            html_body, text_body = render_account_notification_email(title, message, action_url)
            if not text_body:
                text_body = f"{title}\n\n{message}\n\nOpen INVEST IQ: {action_url}"
            smtp_response = await self._send_email(to_email, f"INVEST IQ: {title}", text_body, html_body or None)
            logger.info(
                "email.account_notification.sent",
                provider="smtp",
                recipient=to_email,
                link_origin=self.base_url,
                smtp_response=smtp_response,
            )
            return True
        except Exception as exc:
            logger.error(
                "email.account_notification.failed",
                provider="smtp",
                recipient=to_email,
                link_origin=self.base_url,
                error=type(exc).__name__,
                detail=str(exc),
            )
            return False

    def _build_message(
        self,
        to_email: str,
        subject: str,
        text_content: str,
        html_content: str | None = None,
    ) -> EmailMessage:
        message = EmailMessage()
        formatted_sender = formataddr((self.from_name, self.from_email))
        message["From"] = formatted_sender
        message["Reply-To"] = formatted_sender
        message["To"] = to_email
        message["Subject"] = subject
        message["Date"] = formatdate(localtime=False)
        message["Message-ID"] = make_msgid(domain=self._msgid_domain)
        message["Auto-Submitted"] = "auto-generated"
        message.set_content(text_content, subtype="plain", charset="utf-8")
        if html_content:
            message.add_alternative(html_content, subtype="html", charset="utf-8")
        return message

    async def _send_email(
        self,
        to_email: str,
        subject: str,
        text_content: str,
        html_content: str | None = None,
    ) -> str:
        message = self._build_message(to_email, subject, text_content, html_content)
        _, response_message = await aiosmtplib.send(
            message,
            hostname=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            start_tls=True,
            timeout=20.0,
        )
        return str(response_message).strip()
