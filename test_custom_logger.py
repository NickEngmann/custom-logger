# test_custom_logger.py
import logging
import os
import tempfile
import pytest
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_blocks_binary_data(self):
        """Test that BinaryFilter blocks binary data."""
        filter_obj = BinaryFilter()
        
        # Create a log record with binary message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'binary data here',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False

    def test_filter_blocks_stream_messages(self):
        """Test that BinaryFilter blocks messages containing 'STREAM'."""
        filter_obj = BinaryFilter()
        
        # Create a log record with STREAM in message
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

    def test_filter_allows_text_messages(self):
        """Test that BinaryFilter allows regular text messages."""
        filter_obj = BinaryFilter()
        
        # Create a log record with regular text message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a regular text message',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True

    def test_filter_allows_empty_string(self):
        """Test that BinaryFilter allows empty string messages."""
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

    def test_filter_allows_unicode_text(self):
        """Test that BinaryFilter allows unicode text messages."""
        filter_obj = BinaryFilter()
        
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='Hello 世界 🌍',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True

    def test_filter_blocks_binary_with_stream_substring(self):
        """Test that BinaryFilter blocks messages with 'stream' in different cases."""
        filter_obj = BinaryFilter()
        
        # Test case sensitivity - only uppercase 'STREAM' is blocked
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a stream message',  # lowercase
            args=(),
            exc_info=None
        )
        
        # Should be allowed since only uppercase 'STREAM' is blocked
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_creates_logger(self):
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
            
            # Check for FileHandler
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            assert has_file_handler is True

    def test_get_logger_has_console_handler(self):
        """Test that get_logger adds a console handler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Check for StreamHandler (console)
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            assert has_console_handler is True

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Log a test message
            logger.info('Test message')
            
            # Read the log file to verify repo_url is in the output
            with open(log_file, 'r') as f:
                content = f.read()
            
            # The repo URL should be in the log output
            assert repo_url in content

    def test_get_logger_sets_debug_level(self):
        """Test that get_logger sets the log level to DEBUG."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            assert logger.level == logging.DEBUG

    def test_get_logger_creates_log_file(self):
        """Test that get_logger creates the log file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Log a message to ensure file is created
            logger.info('Test message')
            
            # Check that the file was created
            assert os.path.exists(log_file)

    def test_get_logger_filters_binary_data_to_file(self):
        """Test that binary data is filtered when logging to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Log binary data (should be filtered)
            logger.info(b'binary data')
            
            # Log text data (should be logged)
            logger.info('text data')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the file
            assert b'binary data'.decode() not in content
            # Text data should be in the file
            assert 'text data' in content

    def test_get_logger_filters_stream_messages(self):
        """Test that STREAM messages are filtered."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Log STREAM message (should be filtered)
            logger.info('This is a STREAM message')
            
            # Log regular message (should be logged)
            logger.info('Regular message')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM message should not be in the file
            assert 'STREAM' not in content
            # Regular message should be in the file
            assert 'Regular message' in content


class TestIntegration:
    """Integration tests for the custom logger."""

    def test_logger_with_multiple_messages(self):
        """Test logging multiple messages of different types."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/test/repo'
            
            logger = get_logger(log_file, repo_url)
            
            # Log various types of messages
            logger.debug('Debug message')
            logger.info('Info message')
            logger.warning('Warning message')
            logger.error('Error message')
            logger.critical('Critical message')
            logger.info(b'Binary message')  # Should be filtered
            logger.info('STREAM data')  # Should be filtered
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Check that text messages are present
            assert 'Debug message' in content
            assert 'Info message' in content
            assert 'Warning message' in content
            assert 'Error message' in content
            assert 'Critical message' in content
            
            # Check that filtered messages are not present
            assert 'Binary message' not in content
            assert 'STREAM data' not in content

    def test_logger_repo_url_in_all_messages(self):
        """Test that repo URL appears in all logged messages."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            repo_url = 'https://github.com/NickEngmann/custom-logger'
            
            logger = get_logger(log_file, repo_url)
            
            logger.info('Test message')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert repo_url in content


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
