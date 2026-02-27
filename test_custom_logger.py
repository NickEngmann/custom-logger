# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import BinaryFilter, get_logger

class TestBinaryFilter:
    """Tests for the BinaryFilter class"""
    
    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through the filter"""
        filter_obj = BinaryFilter()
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
        """Test that binary messages are blocked by the filter"""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'\x00\x01\x02 binary data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked"""
        filter_obj = BinaryFilter()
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
        """Test that messages with 'STREAM' as part of another word are blocked"""
        filter_obj = BinaryFilter()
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


class TestGetLogger:
    """Tests for the get_logger function"""
    
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert isinstance(logger, logging.Logger)
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_has_file_handler(self):
        """Test that the logger has a file handler"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            assert has_file_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_has_console_handler(self):
        """Test that the logger has a console handler"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            assert has_console_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the log format includes the repo URL"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log a test message
            logger.info('Test message')
            
            # Read the log file and verify repo URL is in the output
            with open(log_file, 'r') as f:
                content = f.read()
            
            # The repo URL should be in the log output
            assert repo_url in content, f"Repo URL '{repo_url}' not found in log content: {content}"
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_binary_data(self):
        """Test that the logger actually filters out binary data"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            logger.debug(b'\x00\x01 binary data')
            
            # Read the log file and verify binary data was not written
            with open(log_file, 'rb') as f:
                content = f.read()
            
            # The binary data should not be in the log file
            assert b'\x00\x01' not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_stream_messages(self):
        """Test that the logger filters out messages containing 'STREAM'"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            logger.debug('This is STREAM data')
            
            # Read the log file and verify STREAM message was not written
            with open(log_file, 'r') as f:
                content = f.read()
            
            # The STREAM message should not be in the log file
            assert 'STREAM' not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_allows_text_messages(self):
        """Test that the logger allows normal text messages"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            test_message = 'This is a normal text message'
            logger.debug(test_message)
            
            # Read the log file and verify the message was written
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert test_message in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
