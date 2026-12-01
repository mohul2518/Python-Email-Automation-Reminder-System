
import csv
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

# Import email sending function
from .email_sender import send_email


# Main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Folder paths
DATA_DIR = BASE_DIR / "data"
TEMPLATE_DIR = BASE_DIR / "templates"

# Configure Jinja2
environment = Environment(
    loader=FileSystemLoader(str(TEMPLATE_DIR))
)


def load_contacts():
    """Read contact details from contacts.csv."""

    file_path = DATA_DIR / "contacts.csv"

    with open(
        file_path,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        return list(csv.DictReader(file))


def load_reminders():
    """Read reminder details from reminders.csv."""

    file_path = DATA_DIR / "reminders.csv"

    with open(
        file_path,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        return list(csv.DictReader(file))


def generate_email(contact, reminder):
    """Generate personalized HTML email."""

    template_name = (
        reminder["template_name"].strip() + ".html"
    )

    template = environment.get_template(template_name)

    email_body = template.render(
        name=contact["name"],
        title=reminder["title"],
        scheduled_at=reminder["scheduled_at"]
    )

    return email_body


def generate_all_emails():
    """Generate and simulate sending all reminder emails."""

    contacts = load_contacts()
    reminders = load_reminders()

    # Create contact lookup dictionary
    contact_lookup = {
        contact["contact_id"].strip(): contact
        for contact in contacts
    }

    successful = 0
    failed = 0

    print("\nEMAIL AUTOMATION SYSTEM")
    print("=" * 50)

    for reminder in reminders:

        contact_id = reminder["contact_id"].strip()

        contact = contact_lookup.get(contact_id)

        if contact is None:
            print(
                "Contact not found for reminder:",
                reminder["reminder_id"]
            )
            failed += 1
            continue

        # Generate personalized email
        email_body = generate_email(contact, reminder)

        print("\n" + "=" * 50)
        print("EMAIL PREVIEW")
        print("=" * 50)

        print("To:", contact["email"])
        print("Subject:", reminder["title"])
        print("HTML Content:")
        print(email_body)

        # Send or simulate email
        result = send_email(
            recipient=contact["email"],
            subject=reminder["title"],
            html_content=email_body
        )

        if result:
            successful += 1
        else:
            failed += 1

    # Display final report
    print("\n" + "=" * 50)
    print("EMAIL AUTOMATION REPORT")
    print("=" * 50)

    print("Total reminders:", len(reminders))
    print("Successful:", successful)
    print("Failed:", failed)

    print("\nEmail automation process completed.")


if __name__ == "__main__":
    generate_all_emails()
