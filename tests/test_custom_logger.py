# tests/test_custom_logger.py
import logging
import io
import sys
from unittest.mock import patch, MagicMock

import pytest

from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    def test_filter_blocks_bytes_message(self):
        """BinaryFilter should block log records with bytes messages."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"\x00\x01\x02",
            args=(),
            exc_info=None
        )
        assert not filter_obj.filter(record)

    def test_filter_blocks_stream_messages(self):
        """BinaryFilter should block log records containing 'STREAM' in message."""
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
        assert not filter_obj.filter(record)

    def test_filter_allows_text_messages(self):
        """BinaryFilter should allow normal text messages."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Normal log message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record)

    def test_filter_allows_non_string_non_bytes_messages(self):
        """BinaryFilter should allow non-bytes, non-string messages (e.g., dict)."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg={"key": "value"},
            args=(),
            exc_info=None
        )
        # Since msg is not bytes and doesn't contain "STREAM", it should pass
        assert filter_obj.filter(record)


class TestGetLogger:
    def test_get_logger_returns_logger_with_binary_filter(self):
        """get_logger should return a logger with BinaryFilter attached."""
        logger = get_logger("test_logger")
        assert logger.name == "test_logger"
        
        # Check that BinaryFilter is attached to at least one handler
        has_binary_filter = False
        for handler in logger.handlers:
            if isinstance(handler, logging.Handler):
                for f in handler.filters:
                    if isinstance(f, BinaryFilter):
                        has_binary_filter = True
                        break
        assert has_binary_filter