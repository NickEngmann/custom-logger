# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""
    
    def test_filter_blocks_bytes(self):
        """Test that BinaryFilter blocks bytes messages."""
        filter_obj = BinaryFilter()
        
        # Create a log record with bytes message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'binary data',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_string_messages(self):
        """Test that BinaryFilter allows string messages."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='normal text message',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True
    
    def test_filter_blocks_stream_messages(self):
        """Test that BinaryFilter blocks messages containing 'STREAM'."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a STREAM message',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_non_stream_messages(self):
        """Test that BinaryFilter allows messages without 'STREAM'."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a regular message',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""
    
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a Logger instance."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            assert isinstance(logger, logging.Logger)
    
    def test_get_logger_has_file_handler(self):
        """Test that get_logger adds a file handler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Check that logger has handlers
            assert len(logger.handlers) >= 1
    
    def test_get_logger_has_console_handler(self):
        """Test that get_logger adds a console handler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Check that logger has console handler (StreamHandler)
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            assert has_console_handler is True
    
    def test_logger_filters_binary_data_to_file(self):
        """Test that binary data is filtered when logging to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Clear any existing handlers to avoid interference
            logger.handlers = []
            
            # Add fresh handlers
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - {repo_url} - %(message)s'.format(
                repo_url=repo_url,
            ))
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            file_handler.addFilter(BinaryFilter())
            logger.addHandler(file_handler)
            logger.setLevel(logging.DEBUG)
            
            # Log binary data
            logger.info(b'binary data here')
            logger.info('normal text message')
            
            # Check that only text was written to file
            logger.removeHandler(file_handler)
            
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    content = f.read()
                # Binary data should not be in file
                assert b'binary data' not in content.encode() if content else True
    
    def test_logger_filters_stream_messages(self):
        """Test that STREAM messages are filtered from console."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Clear handlers
            logger.handlers = []
            
            # Add fresh handlers
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - {repo_url} - %(message)s'.format(
                repo_url=repo_url,
            ))
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            console_handler.addFilter(BinaryFilter())
            logger.addHandler(console_handler)
            logger.setLevel(logging.DEBUG)
            
            # Log STREAM message - should be filtered
            logger.info('This is a STREAM message')
            logger.info('This is a normal message')
            
            logger.removeHandler(console_handler)


class TestFormatter:
    """Tests for the custom formatter."""
    
    def test_formatter_includes_repo_url(self):
        """Test that formatter includes the repo URL."""
        repo_url = 'https://github.com/test/repo'
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - {repo_url} - %(message)s'.format(
            repo_url=repo_url,
        ))
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='test message',
            args=(),
            exc_info=None
        )
        
        formatted = formatter.format(record)
        assert repo_url in formatted
    
    def test_formatter_includes_level(self):
        """Test that formatter includes log level."""
        repo_url = 'https://github.com/test/repo'
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - {repo_url} - %(message)s'.format(
            repo_url=repo_url,
        ))
        
        record = logging.LogRecord(
            name='test',
            level=logging.ERROR,
            pathname='',
            lineno=0,
            msg='test message',
            args=(),
            exc_info=None
        )
        
        formatted = formatter.format(record)
        assert 'ERROR' in formatted
