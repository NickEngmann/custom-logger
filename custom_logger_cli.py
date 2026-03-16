#!/usr/bin/env python3
"""CLI entry point for custom_logger.

This module provides a command-line interface for the custom_logger library.
"""
import argparse
import logging
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from custom_logger import get_logger, BinaryFilter


def create_cli_logger(log_file: str, repo_url: str = None, level: str = "INFO") -> logging.Logger:
    """Create a logger with CLI configuration.
    
    Args:
        log_file: Path to the log file
        repo_url: Optional repository URL to inject into log messages
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    # Map string level to logging constant
    level_map = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL,
    }
    
    log_level = level_map.get(level.upper(), logging.INFO)
    
    # Create logger with optional repo URL
    if repo_url:
        logger = get_logger(log_file, repo_url)
    else:
        # Create a simple logger without repo URL injection
        logger = logging.getLogger('custom_logger_cli')
        logger.setLevel(log_level)
        
        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        
        # Create file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        
        # Add binary filter to file handler
        binary_filter = BinaryFilter()
        file_handler.addFilter(binary_filter)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        console_handler.addFilter(binary_filter)
        
        # Configure handlers
        file_handler.setLevel(log_level)
        console_handler.setLevel(log_level)
        
        # Add handlers to logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    
    return logger


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description='Custom Logger CLI - A logging tool with binary data filtering'
    )
    
    parser.add_argument(
        '-f', '--file',
        required=True,
        help='Path to the log file'
    )
    
    parser.add_argument(
        '-u', '--url',
        help='Repository URL to inject into log messages'
    )
    
    parser.add_argument(
        '-l', '--level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        help='Log level (default: INFO)'
    )
    
    parser.add_argument(
        '-m', '--message',
        help='Optional message to log immediately'
    )
    
    args = parser.parse_args()
    
    # Create logger
    logger = create_cli_logger(args.file, args.url, args.level)
    
    # Log optional message if provided
    if args.message:
        logger.info(args.message)
    
    # Log startup message
    logger.info('Custom logger initialized')
    if args.url:
        logger.info(f'Repository URL: {args.url}')
    logger.info(f'Log file: {args.file}')
    logger.info(f'Log level: {args.level}')
    
    print(f"Logger initialized. Log file: {args.file}")
    print("Use the logger in your code with: from custom_logger_cli import create_cli_logger")


if __name__ == '__main__':
    main()
