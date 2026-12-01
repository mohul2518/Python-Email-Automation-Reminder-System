# Email Automation & Reminder System

## Project Overview

The Email Automation & Reminder System is a Python-based application designed to automate personalized email reminders. It manages contacts, schedules reminders, generates HTML email templates, records email activity, and provides REST API endpoints.

The project supports simulation mode for safely testing email functionality without sending real emails.

## Features

- Contact management using CSV files and SQLite.
- Personalized HTML email templates.
- Automated email reminders.
- Email simulation and SMTP support.
- Reminder scheduling using APScheduler.
- Email activity logging.
- CSV email report generation.
- FastAPI REST API.
- SQLite database integration.
- Dashboard statistics API.

## Technologies Used

- Python 3.11
- FastAPI
- SQLite
- SQLAlchemy
- Pandas
- APScheduler
- Jinja2
- Uvicorn
- SMTP

## Project Structure

```text
Email-Automation-Reminder-System/
│
├── data/
├── templates/
├── src/
├── outputs/
├── logs/
├── images/
├── docs/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_PROJECT_FOLDER
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Copy `.env.example` to `.env` and update the email settings if required.

Keep `DRY_RUN=true` for testing.

## Running the Application

Start the main application:

```bash
python main.py
```

Use the menu to:

1. Generate and preview emails.
2. Import CSV data into SQLite.
3. Generate email reports.
4. Start the reminder scheduler.
5. Start the FastAPI server.

## API Documentation

Start the API server and visit:

```text
http://127.0.0.1:8000/docs
```

## Email Configuration

The application supports SMTP email delivery.

For Gmail, configure an app password rather than your normal Gmail password.

**Important:** Never upload your `.env` file or email credentials to GitHub.

## Disclaimer

This project is developed for educational and demonstration purposes. Email delivery depends on valid SMTP configuration and network availability.

## Author

Developed as a Python project.
