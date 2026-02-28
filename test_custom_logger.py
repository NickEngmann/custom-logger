# test_custom_logger.py
import logging
import os
import tempfile
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""
    
    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through the filter."""
        filter_obj = BinaryFilter()
        
        # Create a log record with a text message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a text message',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True
    
    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        
        # Create a log record with binary data
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'\x00\x01\x02\x03',  # Binary data
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False
    
    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        
        # Create a log record with STREAM in the message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is STREAM data',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_messages_with_stream_substring(self):
        """Test that messages containing 'STREAM' as substring are blocked."""
        filter_obj = BinaryFilter()
        
        # Create a log record with 'STREAM' as part of a word
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a STREAMING message',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_empty_messages(self):
        """Test that empty messages are allowed."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True
    
    def test_filter_allows_messages_with_partial_binary(self):
        """Test that non-binary messages with special characters are allowed."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='Error: 0x00 0x01 0x02',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""
    
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert isinstance(logger, logging.Logger)
        finally:
            os.unlink(log_file)
    
    def test_get_logger_sets_correct_log_level(self):
        """Test that the logger is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)
    
    def test_get_logger_has_file_handler(self):
        """Test that the logger has a file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            assert has_file_handler is True
        finally:
            os.unlink(log_file)
    
    def test_get_logger_has_console_handler(self):
        """Test that the logger has a console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            assert has_console_handler is True
        finally:
            os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL by checking log output."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log a test message
            logger.info('Test message')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Verify the repo URL is in the log output
            assert repo_url in content
            # Verify the message is in the log output
            assert 'Test message' in content
        finally:
            os.unlink(log_file)
    
    def test_get_logger_filters_binary_data_in_file(self):
        """Test that binary data is filtered in file output."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Log binary data
            logger.debug(b'\x00\x01\x02')
            logger.info('Normal text message')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the file
            assert b'\x00' not in content.encode() if content else True
            # Text message should be in the file
            assert 'Normal text message' in content
        finally:
            os.unlink(log_file)
    
    def test_get_logger_filters_stream_messages(self):
        """Test that STREAM messages are filtered."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Log STREAM message
            logger.info('This is STREAM data')
            logger.info('Normal message')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM message should not be in the file
            assert 'STREAM' not in content
            # Normal message should be in the file
            assert 'Normal message' in content
        finally:
            os.unlink(log_file)


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
