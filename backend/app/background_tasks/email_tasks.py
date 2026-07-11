import asyncio

from app.services.email_service import EmailService


async def send_welcome_email_task(
    email: str,
    full_name: str,
):
    await EmailService.send_welcome_email(
        to_email=email,
        user_name=full_name,
    )

async def send_password_reset_email_task(
    email: str,
    full_name: str,
    token: str
):
    await EmailService.send_password_reset_email(
        to_email=email,
        user_name=full_name,
        reset_token=token,
    )


def send_password_reset_email_background(
    email: str,
    full_name: str,
    token: str
):
    asyncio.create_task(
        send_password_reset_email_task(
            email,
            full_name,
            token,
        )
    )