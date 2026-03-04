# custom_logger.py
import logging
from typing import Optional


class BinaryFilter(logging.Filter):
    """Filter to exclude binary data and STREAM messages from logs."""
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter out binary data and STREAM messages.
        
        Args:
            record: The log record to filter.
            
        Returns:
            True if the record should be logged, False otherwise.
        """
        # Check if the log message contains binary data
        if isinstance(record.msg, bytes):
            return False  # Skip logging binary data
        
        # Check if message contains STREAM indicator
        if isinstance(record.msg, str) and "STREAM" in record.msg:
            return False  # Skip logging binary data to the console
        
        return True  # Allow logging text data


def get_logger(
    log_file: str,
    repo_url: str,
    name: Optional[str] = None
) -> logging.Logger:
    """Create and configure a logger instance.
    
    Args:
        log_file: Path to the log file.
        repo_url: Repository URL to include in log messages.
        name: Optional logger name. If None, uses the repo_url as name.
        
    Returns:
        Configured logger instance.
    """
    # Use repo_url as logger name if no name provided
    logger_name = name or repo_url
    
    # Create a logger with a unique name to avoid handler accumulation
    logger = logging.getLogger(logger_name)
    
    # Clear any existing handlers to prevent duplication
    logger.handlers.clear()
    
    # Set log level
    logger.setLevel(logging.DEBUG)
    
    # Create a custom formatter with repo_url embedded in format string
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(repo_url)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Add repo_url as an extra attribute that will be available in format
    # We'll use a custom filter to inject it
    
    def add_repo_url(record: logging.LogRecord) -> bool:
        """Filter to add repo_url to log records."""
        record.repo_url = repo_url
        return True
    
    repo_url_filter = logging.Filter()
    repo_url_filter.filter = add_repo_url
    
    # Create a file handler
    file_handler = logging.FileHandler(log_file, mode='a')
    file_handler.addFilter(repo_url_filter)
    file_handler.addFilter(BinaryFilter())
    file_handler.setFormatter(formatter)
    
    # Create a console handler
    console_handler = logging.StreamHandler()
    console_handler.addFilter(repo_url_filter)
    console_handler.addFilter(BinaryFilter())
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger
