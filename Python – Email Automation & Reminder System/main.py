
import subprocess
import sys


def run_module(module_name):
    """Run a Python module from the project."""

    try:
        subprocess.run(
            [sys.executable, "-m", module_name],
            check=False
        )
    except KeyboardInterrupt:
        print("\nProcess stopped by user.")

    input("\nPress Enter to return to the main menu...")


def start_api():
    """Start the FastAPI server."""

    print("\nStarting Email Automation API...")
    print("API documentation: http://127.0.0.1:8000/docs")
    print("Press CTRL + C to stop the server.")

    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "src.api:app",
                "--reload"
            ],
            check=False
        )
    except KeyboardInterrupt:
        print("\nAPI server stopped.")

    input("\nPress Enter to return to the main menu...")


def display_menu():
    print("\n")
    print("=" * 55)
    print("       EMAIL AUTOMATION & REMINDER SYSTEM")
    print("=" * 55)

    print("1. Generate and Preview Emails")
    print("2. Import CSV Data into SQLite")
    print("3. Generate Email Report")
    print("4. Start Reminder Scheduler")
    print("5. Start FastAPI Server")
    print("6. Exit")

    print("=" * 55)


def main():

    while True:

        display_menu()

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":

            print("\nGenerating Emails...")
            run_module("src.email_service")

        elif choice == "2":

            print("\nImporting CSV Data...")
            run_module("src.database_import")

        elif choice == "3":

            print("\nGenerating Email Report...")
            run_module("src.report_generator")

        elif choice == "4":

            print("\nStarting Reminder Scheduler...")
            run_module("src.scheduler")

        elif choice == "5":

            start_api()

        elif choice == "6":

            print("\nThank you for using the system!")
            print("Exiting Email Automation System.")
            break

        else:

            print("\nInvalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
