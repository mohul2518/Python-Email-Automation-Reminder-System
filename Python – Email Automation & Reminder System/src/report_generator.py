
import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "outputs"
LOG_FILE = BASE_DIR / "logs" / "email_automation.log"

OUTPUT_DIR.mkdir(exist_ok=True)


def generate_report():

    report_file = OUTPUT_DIR / "email_report.csv"

    records = []

    if not LOG_FILE.exists():
        print("Log file not found.")
        return

    with open(
        LOG_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if "Email simulated for" in line or "Email sent successfully to" in line:

                parts = line.strip().split(" - ", 2)

                timestamp = parts[0] if len(parts) > 0 else ""

                message = parts[2] if len(parts) > 2 else ""

                recipient = ""
                subject = ""

                if "Email simulated for" in message:
                    details = message.split("Email simulated for ", 1)[1]
                    recipient = details.split(" | Subject: ", 1)[0]
                    subject = details.split(" | Subject: ", 1)[1]

                elif "Email sent successfully to" in message:
                    details = message.split("Email sent successfully to ", 1)[1]
                    recipient = details.split(" | Subject: ", 1)[0]
                    subject = details.split(" | Subject: ", 1)[1]

                records.append({
                    "timestamp": timestamp,
                    "recipient": recipient,
                    "subject": subject,
                    "status": "SIMULATED" if "simulated" in message.lower() else "SENT"
                })

    with open(
        report_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "timestamp",
            "recipient",
            "subject",
            "status"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(records)

    print("Email report generated successfully!")
    print("Total records:", len(records))
    print("Report location:", report_file)


if __name__ == "__main__":
    generate_report()
