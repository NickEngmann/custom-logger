# custom_logger.py
import logging

class BinaryFilter(logging.Filter):
    def filter(self, record):
        # Check if the log message contains binary data
        if isinstance(record.msg, bytes):
            return False  # Skip logging binary data
        elif isinstance(record.msg, str) and "STREAM" in record.msg:
            return False  # Skip logging binary data to the console
        return True  # Allow logging text data

def get_logger(log_file: str, repo_url: str, name: str = "custom_logger") -> logging.Logger:
    # Create a custom formatter with repo_url embedded in the format string
    log_format = '%(asctime)s - %(levelname)s - {} - %(message)s'.format(repo_url)
    formatter = logging.Formatter(log_format, datefmt='%Y-%m-%d %H:%M:%S')

    # Create a file handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    # Create an instance of BinaryFilter for the file handler
    file_binary_filter = BinaryFilter()
    # Add the BinaryFilter to the file handler
    file_handler.addFilter(file_binary_filter)

    # Create a console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_binary_filter = BinaryFilter()  # Create an instance of the filter for console
    console_handler.addFilter(console_binary_filter)  # Add the filter to the console handler

    # Create a named logger to avoid conflicts with other libraries
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.handlers = []  # Clear any existing handlers

    # Add the file handler to the logger
    logger.addHandler(file_handler)

    # Add the console handler to the logger for debug and error levels
    console_handler.setLevel(logging.DEBUG)
    logger.addHandler(console_handler)

    return logger
