from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType 
from typing import List
from src.utils.settings import settings
import logging

logger = logging.getLogger(__name__)

async def send_welcome_email(emails:List[str]):
    if not settings.MAIL_USERNAME:
        return

    try:
        conf = ConnectionConfig(
            MAIL_USERNAME=settings.MAIL_USERNAME,
            MAIL_PASSWORD=settings.MAIL_PASSWORD,
            MAIL_FROM=settings.MAIL_FROM,
            MAIL_PORT=settings.MAIL_PORT,
            MAIL_SERVER=settings.MAIL_SERVER,
            MAIL_STARTTLS=False,
            MAIL_SSL_TLS=True,
            USE_CREDENTIALS=True,
            VALIDATE_CERTS=True,
        )
        message = MessageSchema(
            subject="Registration Confirmation",
            recipients=emails,
            body="<p>Hi, Thanks for joining our family...</p>",
            subtype=MessageType.html,
        )
        await FastMail(conf).send_message(message)
    except Exception as e:
        logger.error("Failed to send welcome email: %s", e)