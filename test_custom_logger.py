# test_custom_logger.py
import pytest
import logging
import os
import tempfile
from custom_logger import get_logger, BinaryFilter


class TestBinaryFilter:
    def test_filter_bytes(self):
        """Test that binary data is filtered out"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) == False

    def test_filter_stream(self):
        """Test that STREAM messages are filtered out"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='STREAM data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) == False

    def test_filter_text(self):
        """Test that text messages are allowed"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='This is a normal message',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) == True


class TestGetLogger:
    def test_logger_creation(self):
        """Test that logger is created successfully"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://example.com')
            assert logger is not None
            assert logger.level == logging.DEBUG
            
            # Verify handlers are added
            assert len(logger.handlers) == 2
            
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)

    def test_logger_functionality(self):
        """Test that logger works correctly"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://example.com')
            logger.info('Test message')
            
            # Check that log file was created and has content
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
            assert 'Test message' in content
            assert 'https://example.com' in content
            
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
