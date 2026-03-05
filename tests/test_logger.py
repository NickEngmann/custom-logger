import pytest
import logging
import os
import tempfile
from custom_logger import get_logger, BinaryFilter

class TestBinaryFilter:
    def test_filter_bytes(self):
        """Test that binary data is filtered out"""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) == False

    def test_filter_text(self):
        """Test that text data is allowed"""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Hello World',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) == True

    def test_filter_stream_message(self):
        """Test that messages containing 'STREAM' are filtered"""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM data detected',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) == False

    def test_filter_curly_braces(self):
        """Test that messages with curly braces are handled properly"""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Message with {curly} braces',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) == True

class TestGetLogger:
    def test_logger_creation(self):
        """Test that logger is created successfully"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://example.com')
            assert logger.name == 'custom_logger'
            assert logger.level == logging.DEBUG
            assert len(logger.handlers) == 2  # file and console
            os.unlink(log_file)
        except Exception as e:
            if os.path.exists(log_file):
                os.unlink(log_file)
            raise

    def test_logger_with_curly_braces_message(self):
        """Test that logger handles messages with curly braces"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://example.com')
            # This should not raise an error
            logger.info('Message with {curly} braces')
            os.unlink(log_file)
        except Exception as e:
            if os.path.exists(log_file):
                os.unlink(log_file)
            raise

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
