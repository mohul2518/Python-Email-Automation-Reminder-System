
import os
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from dotenv import load_dotenv

from .database import SessionLocal
from .models import Contact, Reminder
from .email_service import generate_email
from .email_sender import send_email
from .logger_config import get_logger


load_dotenv()

logger = get_logger("ReminderScheduler")

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"


def process_reminder(reminder_id):
    """Process a scheduled reminder from the database."""

    db = SessionLocal()

    try:
        reminder = db.query(Reminder).filter_by(
            reminder_id=reminder_id
        ).first()

        if reminder is None:
            logger.error("Reminder %s not found.", reminder_id)
            return

        if reminder.status != "PENDING":
            logger.info(
                "Reminder %s is already processed: %s",
                reminder_id,
                reminder.status
            )
            return

        contact = db.query(Contact).filter_by(
            contact_id=reminder.contact_id
        ).first()

        if contact is None:
            reminder.status = "FAILED"
            db.commit()
            logger.error(
                "Contact not found for reminder %s.",
                reminder_id
            )
            return

        contact_data = {
            "name": contact.name,
            "email": contact.email,
            "contact_id": str(contact.contact_id),
            "timezone": contact.timezone
        }

        reminder_data = {
            "title": reminder.title,
            "scheduled_at": reminder.scheduled_at.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "template_name": reminder.template_name
        }

        html_content = generate_email(
            contact_data,
            reminder_data
        )

        result = send_email(
            recipient=contact.email,
            subject=reminder.title,
            html_content=html_content
        )

        if result and DRY_RUN:
            reminder.status = "SIMULATED"
        elif result:
            reminder.status = "SENT"
        else:
            reminder.status = "FAILED"

        db.commit()

        logger.info(
            "Reminder %s processed with status %s.",
            reminder_id,
            reminder.status
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Error processing reminder %s.",
            reminder_id
        )

    finally:
        db.close()


def start_scheduler():
    """Load pending reminders and schedule their execution."""

    db = SessionLocal()

    scheduler = BlockingScheduler()

    try:
        reminders = db.query(Reminder).filter_by(
            status="PENDING"
        ).all()

        now = datetime.now()
        scheduled_count = 0

        for reminder in reminders:
            if reminder.scheduled_at <= now:
                logger.warning(
                    "Skipping past reminder %s.",
                    reminder.reminder_id
                )
                continue

            scheduler.add_job(
                process_reminder,
                trigger="date",
                run_date=reminder.scheduled_at,
                args=[reminder.reminder_id],
                id=f"reminder_{reminder.reminder_id}",
                replace_existing=True
            )

            scheduled_count += 1

            logger.info(
                "Reminder %s scheduled for %s.",
                reminder.reminder_id,
                reminder.scheduled_at
            )

        print("\nEMAIL REMINDER SCHEDULER")
        print("=" * 45)
        print("Pending reminders found:", len(reminders))
        print("Jobs scheduled:", scheduled_count)
        print("Simulation mode:", DRY_RUN)

        if scheduled_count == 0:
            print("No future reminders to schedule.")
            return

        print("\nScheduler is running.")
        print("Press CTRL + C to stop.")

    finally:
        db.close()

    try:
        scheduler.start()

    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        print("\nScheduler stopped.")


if __name__ == "__main__":
    start_scheduler()
