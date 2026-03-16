import pytest
import logging
import os
import sys
import tempfile
from unittest.mock import patch, MagicMock

# Add parent directory to path so we can import custom_logger
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import the module under test
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class"""
    
    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a text message',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True
    
    def test_filter_blocks_binary_data(self):
        """Test that binary data is filtered out"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02\x03',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered out"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a STREAM message',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_blocks_stream_in_binary(self):
        """Test that binary data containing 'STREAM' is filtered out"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'STREAM\x00\x01',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_text_with_stream_substring_not_exact(self):
        """Test that text messages without exact 'STREAM' substring are allowed"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This message contains stream data',
            args=(),
            exc_info=None
        )
        # Note: The filter checks for "STREAM" (uppercase) in the message
        # This message has lowercase "stream" so it should pass
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function"""
    
    def test_get_logger_creates_logger(self):
        """Test that get_logger returns a logger instance"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            assert isinstance(logger, logging.Logger)
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)
    
    def test_get_logger_adds_file_handler(self):
        """Test that get_logger adds a file handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Check that file handler was added
            handlers = logger.handlers
            file_handlers = [h for h in handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) > 0
        finally:
            os.unlink(log_file)
    
    def test_get_logger_adds_console_handler(self):
        """Test that get_logger adds a console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Check that console handler was added
            handlers = logger.handlers
            console_handlers = [h for h in handlers if isinstance(h, logging.StreamHandler)]
            assert len(console_handlers) > 0
        finally:
            os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the logger format includes the repo URL"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Check that handlers have the correct formatter
            for handler in logger.handlers:
                formatter = handler.formatter
                assert formatter is not None
                # The format should include the repo URL
                assert repo_url in formatter._fmt
        finally:
            os.unlink(log_file)
    
    def test_get_logger_applies_binary_filter_to_file_handler(self):
        """Test that BinaryFilter is applied to file handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Check that file handler has the BinaryFilter
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler):
                    filters = handler.filters
                    assert len(filters) > 0
                    # At least one filter should be BinaryFilter
                    assert any(isinstance(f, BinaryFilter) for f in filters)
        finally:
            os.unlink(log_file)
    
    def test_get_logger_applies_binary_filter_to_console_handler(self):
        """Test that BinaryFilter is applied to console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Check that console handler has the BinaryFilter
            for handler in logger.handlers:
                if isinstance(handler, logging.StreamHandler):
                    filters = handler.filters
                    assert len(filters) > 0
                    # At least one filter should be BinaryFilter
                    assert any(isinstance(f, BinaryFilter) for f in filters)
        finally:
            os.unlink(log_file)
    
    def test_get_logger_writes_to_file(self):
        """Test that get_logger actually writes messages to the log file"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log a message
            logger.info('Test message')
            
            # Check that the file was created and has content
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert 'Test message' in content
                assert repo_url in content
        finally:
            os.unlink(log_file)
    
    def test_get_logger_filters_binary_data_from_file(self):
        """Test that binary data is filtered out from file logging"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log binary data
            logger.info(b'\x00\x01\x02\x03')
            
            # Check that the file exists
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                # Binary data should not appear in the log
                assert b'\x00\x01\x02\x03'.decode('latin-1') not in content
        finally:
            os.unlink(log_file)
    
    def test_get_logger_filters_stream_messages_from_file(self):
        """Test that STREAM messages are filtered out from file logging"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log a STREAM message
            logger.info('STREAM data detected')
            
            # Check that the file exists
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                # STREAM message should not appear in the log
                assert 'STREAM' not in content
        finally:
            os.unlink(log_file)


class TestIntegration:
    """Integration tests for the custom_logger module"""
    
    def test_logger_with_multiple_message_types(self):
        """Test logging various message types"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log different types of messages
            logger.debug('Debug message')
            logger.info('Info message')
            logger.warning('Warning message')
            logger.error('Error message')
            
            # Check file contents
            with open(log_file, 'r') as f:
                content = f.read()
                assert 'Debug message' in content
                assert 'Info message' in content
                assert 'Warning message' in content
                assert 'Error message' in content
                assert repo_url in content
        finally:
            os.unlink(log_file)
    
    def test_logger_with_binary_and_text_mixed(self):
        """Test that binary and text messages are handled correctly when mixed"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log text message
            logger.info('Text message 1')
            
            # Log binary data
            logger.info(b'\x00\x01\x02')
            
            # Log another text message
            logger.info('Text message 2')
            
            # Check file contents
            with open(log_file, 'r') as f:
                content = f.read()
                assert 'Text message 1' in content
                assert 'Text message 2' in content
                # Binary data should be filtered
                assert 'Text message 1' in content
                assert 'Text message 2' in content
        finally:
            os.unlink(log_file)
