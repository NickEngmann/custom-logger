# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""
    
    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through the filter."""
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
    
    def test_filter_blocks_bytes_messages(self):
        """Test that bytes messages are blocked by the filter."""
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
        """Test that messages containing 'STREAM' are blocked."""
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
    
    def test_filter_blocks_stream_in_substring(self):
        """Test that 'STREAM' is blocked even as part of another word."""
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
    
    def test_filter_allows_mixed_content(self):
        """Test that text with numbers and special chars is allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='Message with numbers 123 and symbols !@#',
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
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert isinstance(logger, logging.Logger)
    
    def test_get_logger_has_file_handler(self):
        """Test that the logger has a file handler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            # Find a FileHandler that has our custom formatter (contains repo_url)
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler):
                    if h.formatter and 'https://github.com/test/repo' in str(h.formatter._fmt):
                        file_handler = h
                        break
            assert file_handler is not None, "No custom FileHandler found"
    
    def test_get_logger_has_console_handler(self):
        """Test that the logger has a console handler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            # Find a StreamHandler that has our custom formatter (contains repo_url)
            console_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.StreamHandler):
                    if h.formatter and 'https://github.com/test/repo' in str(h.formatter._fmt):
                        console_handler = h
                        break
            assert console_handler is not None, "No custom StreamHandler found"
    
    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            logger = get_logger(log_file, repo_url)
            
            # Find a handler with our custom formatter
            custom_handler = None
            for h in logger.handlers:
                if h.formatter and repo_url in str(h.formatter._fmt):
                    custom_handler = h
                    break
            
            assert custom_handler is not None, "No handler with custom formatter found"
    
    def test_get_logger_sets_debug_level(self):
        """Test that the logger level is set to DEBUG."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert logger.level == logging.DEBUG
    
    def test_get_logger_applies_filter_to_file_handler(self):
        """Test that the file handler has the BinaryFilter applied."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Find the custom file handler (one with our formatter)
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler) and h.formatter:
                    if 'https://github.com/test/repo' in str(h.formatter._fmt):
                        file_handler = h
                        break
            
            assert file_handler is not None
            # Check that BinaryFilter is in the filters
            has_binary_filter = any(
                isinstance(f, BinaryFilter) for f in file_handler.filters
            )
            assert has_binary_filter is True
    
    def test_get_logger_applies_filter_to_console_handler(self):
        """Test that the console handler has the BinaryFilter applied."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Find the custom console handler (one with our formatter)
            console_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.StreamHandler) and h.formatter:
                    if 'https://github.com/test/repo' in str(h.formatter._fmt):
                        console_handler = h
                        break
            
            assert console_handler is not None
            # Check that BinaryFilter is in the filters
            has_binary_filter = any(
                isinstance(f, BinaryFilter) for f in console_handler.filters
            )
            assert has_binary_filter is True


class TestLoggerIntegration:
    """Integration tests for the logger functionality."""
    
    def test_logging_text_message_to_file(self):
        """Test that text messages are logged to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            logger.info('Test message')
            
            # Give time for file write
            import time
            time.sleep(0.1)
            
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
            assert 'Test message' in content
    
    def test_logging_binary_message_not_in_file(self):
        """Test that binary messages are not logged to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            logger.info(b'\x00\x01\x02')
            
            import time
            time.sleep(0.1)
            
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
            # Binary data should not be in the file
            assert '\x00' not in content
    
    def test_logging_stream_message_not_in_file(self):
        """Test that STREAM messages are not logged to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            logger.info('This is a STREAM message')
            
            import time
            time.sleep(0.1)
            
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
            # STREAM message should not be in the file
            assert 'STREAM' not in content
