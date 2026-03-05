import logging
import os
import tempfile
import pytest
from custom_logger import BinaryFilter, get_logger


@pytest.fixture(autouse=True)
def cleanup_root_logger():
    """Clean up root logger handlers before each test to avoid accumulation."""
    # Remove all handlers from root logger before each test
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    yield
    # Clean up after test
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_text_message(self):
        """Test that text messages are allowed through."""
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

    def test_filter_bytes_message(self):
        """Test that binary data (bytes) is filtered out."""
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

    def test_filter_stream_message(self):
        """Test that messages containing 'STREAM' are filtered out."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_stream_message_case_sensitive(self):
        """Test that 'stream' (lowercase) is not filtered."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='stream data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_with_args(self):
        """Test filtering with message arguments."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Hello %s',
            args=('world',),
            exc_info=None
        )
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logger instance."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            assert isinstance(logger, logging.Logger)
            assert logger.name == 'root'
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)

    def test_get_logger_creates_file_handler(self):
        """Test that get_logger creates a file handler."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) == 1
        finally:
            os.unlink(log_file)

    def test_get_logger_creates_console_handler(self):
        """Test that get_logger creates a console handler."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            # Filter out FileHandler and pytest's LogCaptureHandler
            console_handlers = [h for h in logger.handlers 
                               if isinstance(h, logging.StreamHandler) 
                               and not isinstance(h, logging.FileHandler)
                               and not h.__class__.__name__ == 'LogCaptureHandler']
            assert len(console_handlers) == 1
        finally:
            os.unlink(log_file)

    def test_get_logger_injects_repo_url_in_format(self):
        """Test that the logger format includes the repo URL."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log a message
            logger.info('Test message')
            
            # Read the log file and check for repo URL
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert repo_url in content
            assert 'Test message' in content
        finally:
            os.unlink(log_file)

    def test_get_logger_filters_binary_data(self):
        """Test that binary data is filtered from logs."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log binary data
            logger.info(b'\x00\x01\x02')
            
            # Read the log file and verify binary data is not logged
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not appear in the log
            assert b'\x00\x01\x02'.decode('utf-8', errors='ignore') not in content
        finally:
            os.unlink(log_file)

    def test_get_logger_filters_stream_messages(self):
        """Test that STREAM messages are filtered from logs."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log a STREAM message
            logger.info('STREAM data here')
            
            # Read the log file and verify STREAM message is not logged
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'STREAM' not in content
        finally:
            os.unlink(log_file)

    def test_get_logger_allows_text_messages(self):
        """Test that text messages are logged correctly."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            # Log a text message
            logger.info('This is a normal message')
            
            # Read the log file and verify the message is logged
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'This is a normal message' in content
        finally:
            os.unlink(log_file)

    def test_get_logger_different_repo_urls(self):
        """Test that different repo URLs are correctly injected."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://custom.repo.url'
            logger = get_logger(log_file, repo_url)
            
            logger.info('Test')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert repo_url in content
        finally:
            os.unlink(log_file)

    def test_get_logger_debug_level(self):
        """Test that logger is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)

    def test_get_logger_console_handler_level(self):
        """Test that console handler is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            # Filter out FileHandler and pytest's LogCaptureHandler
            console_handlers = [h for h in logger.handlers 
                               if isinstance(h, logging.StreamHandler) 
                               and not isinstance(h, logging.FileHandler)
                               and not h.__class__.__name__ == 'LogCaptureHandler']
            assert len(console_handlers) == 1
            assert console_handlers[0].level == logging.DEBUG
        finally:
            os.unlink(log_file)

    def test_get_logger_file_handler_has_binary_filter(self):
        """Test that file handler has the BinaryFilter applied."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) == 1
            
            # Check that the filter is applied
            filters = file_handlers[0].filters
            assert len(filters) > 0
            assert isinstance(filters[0], BinaryFilter)
        finally:
            os.unlink(log_file)

    def test_get_logger_console_handler_has_binary_filter(self):
        """Test that console handler has the BinaryFilter applied."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            # Filter out FileHandler and pytest's LogCaptureHandler
            console_handlers = [h for h in logger.handlers 
                               if isinstance(h, logging.StreamHandler) 
                               and not isinstance(h, logging.FileHandler)
                               and not h.__class__.__name__ == 'LogCaptureHandler']
            assert len(console_handlers) == 1
            
            # Check that the filter is applied
            filters = console_handlers[0].filters
            assert len(filters) > 0
            assert isinstance(filters[0], BinaryFilter)
        finally:
            os.unlink(log_file)

    def test_logger_multiple_messages(self):
        """Test logging multiple messages of different types."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            logger.debug('Debug message')
            logger.info('Info message')
            logger.error('Error message')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'Debug message' in content
            assert 'Info message' in content
            assert 'Error message' in content
        finally:
            os.unlink(log_file)

    def test_logger_with_different_log_levels(self):
        """Test that different log levels work correctly."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmpfile:
            log_file = tmpfile.name
        try:
            repo_url = 'https://github.com/example/repo'
            logger = get_logger(log_file, repo_url)
            
            logger.debug('Debug level')
            logger.info('Info level')
            logger.warning('Warning level')
            logger.error('Error level')
            logger.critical('Critical level')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'Debug level' in content
            assert 'Info level' in content
            assert 'Warning level' in content
            assert 'Error level' in content
            assert 'Critical level' in content
        finally:
            os.unlink(log_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
