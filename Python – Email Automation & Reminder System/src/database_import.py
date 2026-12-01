
import csv
from pathlib import Path
from datetime import datetime

from .database import SessionLocal, create_tables
from .models import Contact, Reminder

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def import_data():
    create_tables()
    db = SessionLocal()

    try:
        contacts_file = DATA_DIR / "contacts.csv"
        reminders_file = DATA_DIR / "reminders.csv"

        with open(
            contacts_file, "r", encoding="utf-8-sig", newline=""
        ) as file:
            contacts = list(csv.DictReader(file))

        with open(
            reminders_file, "r", encoding="utf-8-sig", newline=""
        ) as file:
            reminders = list(csv.DictReader(file))

        for item in contacts:
            contact_id = int(item["contact_id"])

            existing = db.query(Contact).filter_by(
                contact_id=contact_id
            ).first()

            if existing is None:
                db.add(Contact(
                    contact_id=contact_id,
                    name=item["name"],
                    email=item["email"],
                    timezone=item["timezone"]
                ))

        db.commit()

        for item in reminders:
            reminder_id = int(item["reminder_id"])
            contact_id = int(item["contact_id"])

            existing = db.query(Reminder).filter_by(
                reminder_id=reminder_id
            ).first()

            if existing is None:
                scheduled_at = datetime.strptime(
                    item["scheduled_at"],
                    "%Y-%m-%d %H:%M:%S"
                )

                db.add(Reminder(
                    reminder_id=reminder_id,
                    contact_id=contact_id,
                    title=item["title"],
                    scheduled_at=scheduled_at,
                    template_name=item["template_name"],
                    status="PENDING"
                ))

        db.commit()

        print("CSV data imported successfully!")
        print("Contacts:", db.query(Contact).count())
        print("Reminders:", db.query(Reminder).count())

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_data()
