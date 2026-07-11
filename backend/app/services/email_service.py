from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.core.config import (
    SMTP_SERVER,
    SMTP_PORT,
    SMTP_USERNAME,
    SMTP_PASSWORD,
    SMTP_FROM_EMAIL,
    FRONTEND_URL,
)


class EmailService:

    @staticmethod
    async def send_welcome_email(
        to_email: str,
        user_name: str,
    ) -> bool:

        subject = "Welcome to Elevate Skills!"

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0; padding:0; background-color:#f4f6f9; font-family:Arial, sans-serif;">

            <table width="100%" cellpadding="0" cellspacing="0">
                <tr>
                    <td align="center">

                        <table width="600" cellpadding="0" cellspacing="0"
                               style="background:white; margin-top:40px; border-radius:12px; overflow:hidden;">

                            <tr>
                                <td align="center"
                                    style="background:#2563eb; color:white; padding:30px;">
                                    <h1 style="margin:0;">
                                        Elevate Skills
                                    </h1>
                                </td>
                            </tr>

                            <tr>
                                <td style="padding:40px; color:#333;">

                                    <h2>
                                        Welcome, {user_name}! 🎉
                                    </h2>

                                    <p style="line-height:1.8;">
                                        Thank you for joining Elevate Skills.
                                        We're excited to have you on board and
                                        help you achieve your learning goals.
                                    </p>

                                    <p style="line-height:1.8;">
                                        Your account is now active and you can
                                        start exploring courses immediately.
                                    </p>

                                    <div style="text-align:center; margin:35px 0;">
                                        <a href="{FRONTEND_URL}"
                                           style="
                                           background:#2563eb;
                                           color:white;
                                           text-decoration:none;
                                           padding:14px 28px;
                                           border-radius:8px;
                                           font-weight:bold;">
                                            Get Started
                                        </a>
                                    </div>

                                    <hr style="border:none; border-top:1px solid #e5e7eb;">

                                    <p style="color:#666; font-size:14px;">
                                        Best regards,<br>
                                        <strong>Elevate Skills Team</strong>
                                    </p>

                                </td>
                            </tr>

                        </table>

                    </td>
                </tr>
            </table>

        </body>
        </html>
        """

        return await EmailService._send_email(
            to_email=to_email,
            subject=subject,
            html_body=html_body,
        )

    @staticmethod
    async def send_password_reset_email(
        to_email: str,
        user_name: str,
        reset_token: str,
    ) -> bool:

        try:

            reset_link = (
                f"{FRONTEND_URL}/reset-password?token={reset_token}"
            )

            subject = "Reset Your Password"

            html_body = f"""
            <!DOCTYPE html>
            <html>
            <body style="margin:0; padding:0; background-color:#f4f6f9; font-family:Arial, sans-serif;">

                <table width="100%" cellpadding="0" cellspacing="0">
                    <tr>
                        <td align="center">

                            <table width="600"
                                   cellpadding="0"
                                   cellspacing="0"
                                   style="
                                   background:white;
                                   margin-top:40px;
                                   border-radius:12px;
                                   overflow:hidden;">

                                <tr>
                                    <td align="center"
                                        style="background:#dc2626; color:white; padding:30px;">
                                        <h1 style="margin:0;">
                                            Password Reset Request
                                        </h1>
                                    </td>
                                </tr>

                                <tr>
                                    <td style="padding:40px; color:#333;">

                                        <h2>
                                            Hello {user_name},
                                        </h2>

                                        <p style="line-height:1.8;">
                                            We received a request to reset your
                                            password for your Elevate Skills account.
                                        </p>

                                        <p style="line-height:1.8;">
                                            Click the button below to create
                                            a new password.
                                        </p>

                                        <div style="text-align:center; margin:35px 0;">
                                            <a href="{reset_link}"
                                               style="
                                               background:#dc2626;
                                               color:white;
                                               text-decoration:none;
                                               padding:14px 28px;
                                               border-radius:8px;
                                               font-weight:bold;">
                                                Reset Password
                                            </a>
                                        </div>

                                        <p style="color:#555;">
                                            This link will expire in
                                            <strong>15 minutes</strong>.
                                        </p>

                                        <p style="color:#555;">
                                            If you didn't request a password
                                            reset, you can safely ignore this email.
                                        </p>

                                        <hr style="border:none; border-top:1px solid #e5e7eb;">

                                        <p style="color:#666; font-size:14px;">
                                            Best regards,<br>
                                            <strong>Elevate Skills Team</strong>
                                        </p>

                                    </td>
                                </tr>

                            </table>

                        </td>
                    </tr>
                </table>

            </body>
            </html>
            """

            return await EmailService._send_email(
                to_email=to_email,
                subject=subject,
                html_body=html_body,
            )

        except Exception as e:
            print(e)
            return False

    @staticmethod
    async def _send_email(
        to_email: str,
        subject: str,
        html_body: str,
    ) -> bool:

        try:

            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = SMTP_FROM_EMAIL
            message["To"] = to_email

            message.attach(
                MIMEText(html_body, "html")
            )

            await aiosmtplib.send(
                message,
                hostname=SMTP_SERVER,
                port=SMTP_PORT,
                username=SMTP_USERNAME,
                password=SMTP_PASSWORD,
                start_tls=True,
            )

            return True

        except Exception as e:
            print(f"Email sending failed: {e}")
            return False
