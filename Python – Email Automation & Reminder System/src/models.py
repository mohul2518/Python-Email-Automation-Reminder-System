
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from .database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    contact_id = Column(Integer, unique=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    timezone = Column(String, default="Asia/Kolkata")

    reminders = relationship(
        "Reminder",
        back_populates="contact"
    )


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    reminder_id = Column(Integer, unique=True, index=True)
    contact_id = Column(
        Integer,
        ForeignKey("contacts.contact_id")
    )
    title = Column(String, nullable=False)
    scheduled_at = Column(DateTime, nullable=False)
    template_name = Column(String, nullable=False)
    status = Column(String, default="PENDING")

    contact = relationship(
        "Contact",
        back_populates="reminders"
    )


class EmailLog(Base):
    __tablename__ = "email_logs"

    id = Column(Integer, primary_key=True, index=True)
    recipient = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    status = Column(String, nullable=False)
    sent_at = Column(DateTime, nullable=False)
