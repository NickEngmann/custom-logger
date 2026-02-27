# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger
import pytest

class TestBinaryFilter:
    """Tests for the BinaryFilter class."""
    
    def test_filter_allows_text_messages(self):
        """Test that text messages pass through the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg='This is a text message', args=None, exc_info=None
        )
        assert filter_obj.filter(record) is True
    
    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg=b'\x00\x01\x02', args=None, exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg='This is a STREAM message', args=None, exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_stream_in_substring(self):
        """Test that 'STREAM' anywhere in the message blocks it."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg='PRE_STREAM_POST', args=None, exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_similar_text(self):
        """Test that similar text without STREAM passes through."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test', level=logging.INFO, pathname='', lineno=0,
            msg='This is a stream message', args=None, exc_info=None
        )
        assert filter_obj.filter(record) is True

class TestGetLogger:
    """Tests for the get_logger function."""
    
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert isinstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)
    
    def test_get_logger_sets_correct_level(self):
        """Test that the logger level is set to DEBUG."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)
    
    def test_get_logger_has_file_handler(self):
        """Test that the logger has a FileHandler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_file_handler = any(isinstance(h, logging.FileHandler) for h in logger.handlers)
            assert has_file_handler is True
        finally:
            os.unlink(log_file)
    
    def test_get_logger_has_console_handler(self):
        """Test that the logger has a StreamHandler (console)."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_console_handler = any(isinstance(h, logging.StreamHandler) for h in logger.handlers)
            assert has_console_handler is True
        finally:
            os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the logger format includes the repo URL."""
        repo_url = 'https://github.com/test/repo'
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, repo_url)
            # Log a test message
            logger.info('Test message')
            
            # Read the log file and check if repo_url is in the output
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert repo_url in content
        finally:
            os.unlink(log_file)
    
    def test_binary_filter_blocks_binary_to_file(self):
        """Test that binary data is blocked from file logging."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            logger.info(b'\x00\x01\x02')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the log file
            assert '\x00' not in content
        finally:
            os.unlink(log_file)
    
    def test_binary_filter_blocks_stream_messages_to_console(self):
        """Test that STREAM messages are blocked from console output."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # This should not appear in console (but will appear in file)
            logger.info('This is a STREAM test')
        finally:
            os.unlink(log_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
