from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid

import aiosmtplib
from observability import get_logger

from src.config import Settings

logger = get_logger(__name__)


class SMTPEmailService:
    def __init__(self, settings: Settings):
        self.host = settings.smtp_host
        self.port = settings.smtp_port
        self.username = settings.smtp_username
        self.password = settings.smtp_password.get_secret_value()
        self.from_email = settings.smtp_from_email
        self.from_name = getattr(settings, "email_from_name", "INVEST IQ")
        self.frontend_url = settings.frontend_url.rstrip("/")

    async def send_verification_email(self, to_email: str, token: str) -> bool:
        try:
            verify_url = f"{self.frontend_url}/verify-email?token={token}"
            subject = "Verify your INVEST IQ account"
            text_content = (
                "Welcome to INVEST IQ.\n\n"
                f"Verify your email address using the link below (valid for 24 hours):\n"
                f"{verify_url}\n\n"
                "If you did not create an INVEST IQ account, you can safely ignore this email."
            )
            html_content = (
                "<p>Welcome to <strong>INVEST IQ</strong>.</p>"
                "<p>Verify your email address using the link below (valid for 24 hours):</p>"
                f'<p><a href="{verify_url}">Verify Email Address</a></p>'
                "<p>If you did not create an INVEST IQ account, you can safely ignore this email.</p>"
            )

            smtp_response = await self._send_email(to_email, subject, text_content, html_content)
            logger.info(
                "email.verification.sent",
                provider="smtp",
                recipient=to_email,
                smtp_response=smtp_response,
            )
            return True

        except Exception as exc:
            logger.error(
                "email.verification.failed",
                provider="smtp",
                recipient=to_email,
                error=type(exc).__name__,
                detail=str(exc),
            )
            return False

    async def send_password_reset_email(self, to_email: str, token: str) -> bool:
        try:
            reset_url = f"{self.frontend_url}/reset-password?token={token}"
            subject = "Reset your INVEST IQ password"
            text_content = (
                "A password reset was requested for your INVEST IQ account.\n\n"
                f"Reset your password using the single-use link below (valid for 1 hour):\n"
                f"{reset_url}\n\n"
                "If you did not request a password reset, you can safely ignore this email."
            )
            html_content = (
                "<p>A password reset was requested for your <strong>INVEST IQ</strong> account.</p>"
                "<p>Use the single-use link below to choose a new password (valid for 1 hour):</p>"
                f'<p><a href="{reset_url}">Reset Password</a></p>'
                "<p>If you did not request a password reset, you can safely ignore this email.</p>"
            )

            smtp_response = await self._send_email(to_email, subject, text_content, html_content)
            logger.info(
                "email.password_reset.sent",
                provider="smtp",
                recipient=to_email,
                smtp_response=smtp_response,
            )
            return True

        except Exception as exc:
            logger.error(
                "email.password_reset.failed",
                provider="smtp",
                recipient=to_email,
                error=type(exc).__name__,
                detail=str(exc),
            )
            return False

    async def _send_email(
        self,
        to_email: str,
        subject: str,
        text_content: str,
        html_content: str | None = None,
    ) -> str:
        message = EmailMessage()
        message["From"] = formataddr((self.from_name, self.from_email))
        message["To"] = to_email
        message["Subject"] = subject
        message["Date"] = formatdate(localtime=True)
        message["Message-ID"] = make_msgid(domain="investiq.local")
        message.set_content(text_content)
        if html_content:
            message.add_alternative(html_content, subtype="html")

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
