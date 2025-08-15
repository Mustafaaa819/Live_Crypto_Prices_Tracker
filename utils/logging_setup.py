import logging
import os
from datetime import datetime

def logging_setup():
    os.makedirs("logs", exist_ok=True)
    log_filename = f"logs/tracker_{datetime.now().strftime('%y-%m-%d')}.log"

    logger = logging.getLogger("Live_crypto_tracker")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        file_handler = logging.FileHandler(log_filename)
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    return logger
