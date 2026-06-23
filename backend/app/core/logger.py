import logging
import os
import sys
from logging.handlers import TimedRotatingFileHandler
from app.core.config import LOGS_DIR, LOG_LEVEL

def setup_logging():
    """
    Configures application-wide logging.
    - Console output with clean format.
    - Daily rotating log files under backend/storage/logs/finai_guard.log.
    - Stale log retention of exactly 5 days (older logs get deleted automatically).
    - Captures and merges FastAPI and Uvicorn loggers into the same formatting and log files.
    """
    # Create logs directory if it doesn't exist
    os.makedirs(LOGS_DIR, exist_ok=True)

    # Determine log level
    level_name = LOG_LEVEL.upper()
    level = getattr(logging, level_name, logging.INFO)
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Clear existing handlers to prevent duplicate formatting/output (e.g., during live reloads)
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    # Format of logs
    log_format = "[%(asctime)s] %(levelname)-8s [%(name)s:%(filename)s:%(lineno)d] - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    formatter = logging.Formatter(log_format, datefmt=date_format)
    
    # 1. Console Handler (Standard Output)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)
    root_logger.addHandler(console_handler)
    
    # 2. Daily Timed Rotating File Handler
    # - when="midnight": Rotates the log file daily at midnight
    # - interval=1: Rotates every day
    # - backupCount=5: Retains a maximum of 5 days of history. Stale logs beyond 5 days are deleted.
    # - delay=True: Delays opening the file until the first logging event occurs.
    log_file_path = os.path.join(LOGS_DIR, "finai_guard.log")
    file_handler = TimedRotatingFileHandler(
        filename=log_file_path,
        when="midnight",
        interval=1,
        backupCount=5,
        encoding="utf-8",
        delay=True
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)
    root_logger.addHandler(file_handler)
    
    # 3. Hijack/Redirect FastAPI and Uvicorn loggers so they propagate to our root logger handlers
    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access", "fastapi"):
        logger = logging.getLogger(logger_name)
        logger.handlers.clear()
        logger.propagate = True
        
    logging.info("Logging successfully initialized. Daily rotating log files will be saved in: %s (Max retention: 5 days)", log_file_path)
