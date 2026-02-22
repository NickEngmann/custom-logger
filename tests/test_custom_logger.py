import logging
import io
import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Add parent directory to path to find custom_logger module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from custom_logger import BinaryFilter, get_logger
except ImportError:
    # Try alternative import paths
    try:
        from ..custom_logger import BinaryFilter, get_logger
    except ImportError:
        from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_blocks_bytes_message(self):
        """Test that BinaryFilter blocks log records with bytes messages."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"\x89PNG\r\n\x1a\n",  # Binary data
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_messages_containing_stream(self):
        """Test that BinaryFilter blocks log messages containing 'STREAM'."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is STREAM data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_text_messages(self):
        """Test that BinaryFilter allows normal text messages."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a normal log message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_allows_non_stream_text_with_binary_like_content(self):
        """Test that BinaryFilter allows text that contains 'stream' but not 'STREAM'."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is stream data (lowercase)",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_handles_empty_message(self):
        """Test that BinaryFilter handles empty messages."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_allows_unicode_text(self):
        """Test that BinaryFilter allows unicode text."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Hello 世界 🌍",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        logger = get_logger("test_logger")
        assert isinstance(logger, logging.Logger)

    def test_get_logger_has_binary_filter(self):
        """Test that get_logger adds BinaryFilter to handlers."""
        logger = get_logger("test_binary_logger")
        binary_filter_found = False
        for handler in logger.handlers:
            for f in handler.filters:
                if isinstance(f, BinaryFilter):
                    binary_filter_found = True
                    break
        assert binary_filter_found

    def test_get_logger_configures_handlers(self):
        """Test that get_logger configures at least one handler."""
        logger = get_logger("test_handler_logger")
        assert len(logger.handlers) > 0

    def test_get_logger_sets_correct_level(self):
        """Test that get_logger sets the logger level."""
        logger = get_logger("test_level_logger", level=logging.DEBUG)
        assert logger.level == logging.DEBUG