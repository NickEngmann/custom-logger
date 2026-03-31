# tests/test_new_feature.py
import logging
import pytest
from custom_logger import BinaryFilter

class TestBinaryFilter:
    def setup_method(self):
        self.filter = BinaryFilter()
    
    def test_filter_allows_string_messages(self):
        """Test that normal string messages are allowed"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="This is a normal log message", args=(), exc_info=None
        )
        assert self.filter.filter(record) is True
    
    def test_filter_blocks_bytes_messages(self):
        """Test that binary data messages are blocked"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg=b"binary data", args=(), exc_info=None
        )
        assert self.filter.filter(record) is False
    
    def test_filter_blocks_messages_containing_stream(self):
        """Test that messages containing 'STREAM' are blocked"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="This contains STREAM in the message", args=(), exc_info=None
        )
        assert self.filter.filter(record) is False
    
    def test_filter_allows_messages_without_stream(self):
        """Test that messages without 'STREAM' are allowed"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="This message has no STREAM", args=(), exc_info=None
        )
        assert self.filter.filter(record) is True
    
    def test_filter_handles_dict_messages(self):
        """Test that dict messages are handled safely without TypeError"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg={"key": "value"}, args=(), exc_info=None
        )
        # Should not raise TypeError and should allow the message
        assert self.filter.filter(record) is True
    
    def test_filter_handles_dict_with_stream_in_string_repr(self):
        """Test that dict messages containing 'STREAM' in their string representation are blocked"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg={"data": "STREAM"}, args=(), exc_info=None
        )
        # Should block because str(dict) contains 'STREAM'
        assert self.filter.filter(record) is False
    
    def test_filter_handles_exception_messages(self):
        """Test that exception objects are handled safely"""
        try:
            raise ValueError("test error")
        except ValueError as e:
            record = logging.LogRecord(
                name="test", level=logging.ERROR, pathname="", lineno=0,
                msg=e, args=(), exc_info=None
            )
            # Should not raise TypeError and should allow the message
            assert self.filter.filter(record) is True
    
    def test_filter_handles_integer_messages(self):
        """Test that integer messages are handled safely"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg=42, args=(), exc_info=None
        )
        # Should not raise TypeError and should allow the message
        assert self.filter.filter(record) is True
    
    def test_filter_handles_none_messages(self):
        """Test that None messages are handled safely"""
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg=None, args=(), exc_info=None
        )
        # Should not raise TypeError and should allow the message
        assert self.filter.filter(record) is True