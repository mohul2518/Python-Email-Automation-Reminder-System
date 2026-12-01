
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

from dotenv import load_dotenv

from .logger_config import get_logger

load_dotenv()

logger = get_logger("EmailSender")

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"


def save_email_log(recipient, subject, status):
    """Save email activity in the SQLite database."""

    try:
        # Imports are inside the function to avoid circular imports.
        from .database import SessionLocal
        from .models import EmailLog

        db = SessionLocal()

        try:
            log_entry = EmailLog(
                recipient=recipient,
                subject=subject,
                status=status,
                sent_at=datetime.now()
            )

            db.add(log_entry)
            db.commit()

        finally:
            db.close()

    except Exception:
        logger.exception("Could not save email log to database.")


def send_email(recipient, subject, html_content):

    # SIMULATION MODE
    if DRY_RUN:
        print("\n[SIMULATION MODE]")
        print("Email would be sent to:", recipient)
        print("Subject:", subject)
        print("Email not actually sent.")

        logger.info(
            "Email simulated for %s | Subject: %s",
            recipient,
            subject
        )

        save_email_log(
            recipient,
            subject,
            "SIMULATED"
        )

        return True

    # CHECK EMAIL CREDENTIALS
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("Email credentials are missing.")

        logger.error("Email credentials are missing.")

        save_email_log(
            recipient,
            subject,
            "FAILED"
        )

        return False

    # CREATE EMAIL MESSAGE
    message = EmailMessage()

    message["From"] = SENDER_EMAIL
    message["To"] = recipient
    message["Subject"] = subject

    message.set_content(
        "Please view this email in an HTML-compatible email client."
    )

    message.add_alternative(
        html_content,
        subtype="html"
    )

    # SEND EMAIL
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()

            server.login(
                SENDER_EMAIL,
                SENDER_PASSWORD
            )

            server.send_message(message)

        print("Email sent successfully to:", recipient)

        logger.info(
            "Email sent successfully to %s | Subject: %s",
            recipient,
            subject
        )

        save_email_log(
            recipient,
            subject,
            "SENT"
        )

        return True

    except Exception as error:
        print("Email sending failed:", error)

        logger.exception(
            "Email sending failed for %s",
            recipient
        )

        save_email_log(
            recipient,
            subject,
            "FAILED"
        )

        return False
