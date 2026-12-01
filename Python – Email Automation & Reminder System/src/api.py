
from pathlib import Path
from datetime import datetime
from collections import Counter

from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from jinja2 import Environment, FileSystemLoader

from .database import get_database
from .models import Contact, Reminder, EmailLog
from .email_sender import send_email, DRY_RUN


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="Email Automation & Reminder System",
    description="API for managing contacts, reminders and email automation",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

template_environment = Environment(
    loader=FileSystemLoader(BASE_DIR / "templates")
)


# --------------------------------------------------
# PYDANTIC MODELS
# --------------------------------------------------

class ContactCreate(BaseModel):
    contact_id: int
    name: str
    email: EmailStr
    timezone: str = "Asia/Kolkata"


class ContactUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    timezone: str | None = None


class ReminderCreate(BaseModel):
    reminder_id: int
    contact_id: int
    title: str
    scheduled_at: datetime
    template_name: str


class ReminderUpdate(BaseModel):
    contact_id: int | None = None
    title: str | None = None
    scheduled_at: datetime | None = None
    template_name: str | None = None


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def contact_data(contact):
    return {
        "id": contact.id,
        "contact_id": contact.contact_id,
        "name": contact.name,
        "email": contact.email,
        "timezone": contact.timezone
    }


def reminder_data(reminder):
    return {
        "id": reminder.id,
        "reminder_id": reminder.reminder_id,
        "contact_id": reminder.contact_id,
        "title": reminder.title,
        "scheduled_at": reminder.scheduled_at.isoformat(),
        "template_name": reminder.template_name,
        "status": reminder.status
    }


def email_log_data(log):
    return {
        "id": log.id,
        "recipient": log.recipient,
        "subject": log.subject,
        "status": log.status,
        "sent_at": log.sent_at.isoformat()
    }


# --------------------------------------------------
# HOME / FRONTEND
# --------------------------------------------------

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "templates" / "dashboard.html")


# --------------------------------------------------
# CONTACT APIs
# --------------------------------------------------

@app.get("/contacts")
def get_contacts(db: Session = Depends(get_database)):
    contacts = db.query(Contact).all()
    return [contact_data(contact) for contact in contacts]


@app.get("/contacts/{contact_id}")
def get_contact(contact_id: int, db: Session = Depends(get_database)):
    contact = db.query(Contact).filter(
        Contact.contact_id == contact_id
    ).first()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    return contact_data(contact)


@app.post("/contacts")
def create_contact(data: ContactCreate, db: Session = Depends(get_database)):
    existing = db.query(Contact).filter(
        (Contact.contact_id == data.contact_id) |
        (Contact.email == str(data.email))
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Contact ID or email already exists"
        )

    contact = Contact(**data.model_dump())

    db.add(contact)
    db.commit()
    db.refresh(contact)

    return contact_data(contact)


@app.put("/contacts/{contact_id}")
def update_contact(
    contact_id: int,
    data: ContactUpdate,
    db: Session = Depends(get_database)
):
    contact = db.query(Contact).filter(
        Contact.contact_id == contact_id
    ).first()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    updates = data.model_dump(exclude_unset=True)

    if "email" in updates:
        duplicate = db.query(Contact).filter(
            Contact.email == str(updates["email"]),
            Contact.contact_id != contact_id
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=400,
                detail="Email already belongs to another contact"
            )

    for key, value in updates.items():
        setattr(contact, key, value)

    db.commit()
    db.refresh(contact)

    return contact_data(contact)


@app.delete("/contacts/{contact_id}")
def delete_contact(contact_id: int, db: Session = Depends(get_database)):
    contact = db.query(Contact).filter(
        Contact.contact_id == contact_id
    ).first()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    linked_reminder = db.query(Reminder).filter(
        Reminder.contact_id == contact_id
    ).first()

    if linked_reminder:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete contact because reminders are linked to it"
        )

    db.delete(contact)
    db.commit()

    return {"message": "Contact deleted successfully"}


# --------------------------------------------------
# REMINDER APIs
# --------------------------------------------------

@app.get("/reminders")
def get_reminders(db: Session = Depends(get_database)):
    reminders = db.query(Reminder).all()
    return [reminder_data(reminder) for reminder in reminders]


@app.get("/reminders/{reminder_id}")
def get_reminder(reminder_id: int, db: Session = Depends(get_database)):
    reminder = db.query(Reminder).filter(
        Reminder.reminder_id == reminder_id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    return reminder_data(reminder)


@app.post("/reminders")
def create_reminder(
    data: ReminderCreate,
    db: Session = Depends(get_database)
):
    existing = db.query(Reminder).filter(
        Reminder.reminder_id == data.reminder_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Reminder ID already exists"
        )

    contact = db.query(Contact).filter(
        Contact.contact_id == data.contact_id
    ).first()

    if not contact:
        raise HTTPException(
            status_code=404,
            detail="Contact not found"
        )

    reminder = Reminder(
        **data.model_dump(),
        status="PENDING"
    )

    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    return reminder_data(reminder)


@app.put("/reminders/{reminder_id}")
def update_reminder(
    reminder_id: int,
    data: ReminderUpdate,
    db: Session = Depends(get_database)
):
    reminder = db.query(Reminder).filter(
        Reminder.reminder_id == reminder_id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    if reminder.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="Only pending reminders can be updated"
        )

    updates = data.model_dump(exclude_unset=True)

    if "contact_id" in updates:
        contact = db.query(Contact).filter(
            Contact.contact_id == updates["contact_id"]
        ).first()

        if not contact:
            raise HTTPException(status_code=404, detail="Contact not found")

    for key, value in updates.items():
        setattr(reminder, key, value)

    db.commit()
    db.refresh(reminder)

    return reminder_data(reminder)


@app.delete("/reminders/{reminder_id}")
def delete_reminder(
    reminder_id: int,
    db: Session = Depends(get_database)
):
    reminder = db.query(Reminder).filter(
        Reminder.reminder_id == reminder_id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    db.delete(reminder)
    db.commit()

    return {"message": "Reminder deleted successfully"}


# --------------------------------------------------
# MANUAL EMAIL SENDING
# --------------------------------------------------

@app.post("/reminders/{reminder_id}/send")
def send_reminder(
    reminder_id: int,
    db: Session = Depends(get_database)
):
    reminder = db.query(Reminder).filter(
        Reminder.reminder_id == reminder_id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    if reminder.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="Only pending reminders can be sent"
        )

    contact = db.query(Contact).filter(
        Contact.contact_id == reminder.contact_id
    ).first()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    try:
        template = template_environment.get_template(
            f"{reminder.template_name}.html"
        )

        html_content = template.render(
            name=contact.name,
            title=reminder.title,
            scheduled_at=reminder.scheduled_at
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Email template error: {error}"
        )

    success = send_email(
        contact.email,
        reminder.title,
        html_content
    )

    if success:
        reminder.status = "SIMULATED" if DRY_RUN else "SENT"
    else:
        reminder.status = "FAILED"

    db.commit()
    db.refresh(reminder)

    return {
        "message": "Email processed successfully" if success else "Email sending failed",
        "status": reminder.status
    }


# --------------------------------------------------
# EMAIL LOG APIs
# --------------------------------------------------

@app.get("/email-logs")
def get_email_logs(db: Session = Depends(get_database)):
    logs = db.query(EmailLog).order_by(
        EmailLog.id.desc()
    ).all()

    return [email_log_data(log) for log in logs]


# --------------------------------------------------
# DASHBOARD STATISTICS
# --------------------------------------------------

@app.get("/dashboard/stats")
def dashboard_statistics(db: Session = Depends(get_database)):

    total_contacts = db.query(Contact).count()
    total_reminders = db.query(Reminder).count()

    reminders = db.query(Reminder).all()
    email_logs = db.query(EmailLog).all()

    reminder_counts = dict(
        Counter(reminder.status for reminder in reminders)
    )

    email_counts = dict(
        Counter(log.status for log in email_logs)
    )

    return {
        "total_contacts": total_contacts,
        "total_reminders": total_reminders,
        "pending_reminders": reminder_counts.get("PENDING", 0),
        "sent_reminders": (
            reminder_counts.get("SENT", 0) +
            reminder_counts.get("SIMULATED", 0)
        ),
        "reminder_status_counts": reminder_counts,
        "email_log_status_counts": email_counts
    }
