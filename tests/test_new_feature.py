# tests/test_new_feature.py
import logging
import pytest
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    def test_filter_allows_string_messages(self):
        """Test that string messages are allowed through the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="This is a normal string message", args=(), exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_bytes_messages(self):
        """Test that bytes messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg=b"binary data", args=(), exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_string_messages_containing_stream(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="This is a STREAM message", args=(), exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_non_string_messages(self):
        """Test that non-string/non-bytes messages (e.g., dict, int) are allowed."""
        filter_obj = BinaryFilter()
        
        # Test with dict
        record_dict = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg={"key": "value"}, args=(), exc_info=None
        )
        assert filter_obj.filter(record_dict) is True
        
        # Test with int
        record_int = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg=42, args=(), exc_info=None
        )
        assert filter_obj.filter(record_int) is True
        
        # Test with None
        record_none = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg=None, args=(), exc_info=None
        )
        assert filter_obj.filter(record_none) is True

    def test_filter_handles_exception_objects(self):
        """Test that exception objects passed as msg are handled safely."""
        filter_obj = BinaryFilter()
        exc = ValueError("Something went wrong")
        record = logging.LogRecord(
            name="test", level=logging.ERROR, pathname="", lineno=0,
            msg=exc, args=(), exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_does_not_crash_on_empty_string(self):
        """Test that empty string messages don't cause issues."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="", args=(), exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_does_not_crash_on_unicode_strings(self):
        """Test that unicode strings are handled correctly."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="Hello 世界 🌍", args=(), exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_stream_in_substring(self):
        """Test that 'STREAM' in any part of the string blocks the message."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="PreSTREAMpost", args=(), exc_info=None
        )
        assert filter_obj.filter(record) is False