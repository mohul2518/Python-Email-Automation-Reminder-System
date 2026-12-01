
import logging
from pathlib import Path

# Main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Logs directory
LOG_DIR = BASE_DIR / "logs"

# Create logs directory if it doesn't exist
LOG_DIR.mkdir(exist_ok=True)

# Log file path
LOG_FILE = LOG_DIR / "email_automation.log"


def get_logger(name="EmailAutomation"):

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers
    if not logger.handlers:

        # File handler
        file_handler = logging.FileHandler(
            LOG_FILE,
            encoding="utf-8"
        )

        # Console handler
        console_handler = logging.StreamHandler()

        # Log format
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )

        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


if __name__ == "__main__":

    logger = get_logger()

    logger.info("Email Automation System started.")
    logger.warning("This is a sample warning.")
    logger.error("This is a sample error.")

    print("Logging system tested successfully.")
