# logic/logger.py

import logging
import os
import datetime

def setup_logging(log_dir='logs', log_filename='app.log'):
    """
    Sets up a logger for the application.
    Logs will be written to a file in the specified log_dir.

    Args:
        log_dir (str): The directory where log files will be stored.
        log_filename (str): The name of the log file.

    Returns:
        logging.Logger: The configured logger instance.
    """
    # Determine the absolute path for the log directory
    current_script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root_dir = os.path.abspath(os.path.join(current_script_dir, '..'))
    full_log_dir = os.path.join(project_root_dir, log_dir)

    # Create the log directory if it doesn't exist
    os.makedirs(full_log_dir, exist_ok=True)

    log_file_path = os.path.join(full_log_dir, log_filename)

    logger = logging.getLogger("WebcamSecurityApp")
    logger.setLevel(logging.INFO) # Set default logging level

    # Ensure handlers are not duplicated if setup_logging is called multiple times
    if not logger.handlers:
        # File handler
        file_handler = logging.FileHandler(log_file_path)
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

        # Console handler (optional, for debugging during development)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO) # Can be set to DEBUG for more verbose console output
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    return logger

# Global logger instance for easy import
app_logger = setup_logging()

# Add a get_logs function to the logger for the GUI to read from
def get_logs_content(log_dir='logs', log_filename='app.log'):
    current_script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root_dir = os.path.abspath(os.path.join(current_script_dir, '..'))
    full_log_file_path = os.path.join(project_root_dir, log_dir, log_filename)
    try:
        with open(full_log_file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "No log file found yet."
    except Exception as e:
        return f"Error reading log file: {e}"

