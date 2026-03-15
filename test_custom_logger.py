"""Tests for custom_logger module."""
import logging
import tempfile
import os
from unittest.mock import patch, MagicMock
import pytest

from custom_logger import BinaryFilter, get_logger


@pytest.fixture(autouse=True)
def cleanup_logger():
    """Clean up any handlers from root logger before each test."""
    # Clear existing handlers before test to avoid pollution from previous tests
    root_logger = logging.getLogger()
    handlers_to_remove = []
    for handler in root_logger.handlers[:]:
        # Keep handlers from test infrastructure, remove custom ones
        if hasattr(handler, 'baseFilename'):
            handlers_to_remove.append(handler)
    for handler in handlers_to_remove:
        root_logger.removeHandler(handler)


class TestBinaryFilter:
    """Tests for BinaryFilter class."""

    def test_filter_bytes_data(self):
        """Test that binary data is filtered out."""
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) is False

    def test_filter_stream_data(self):
        """Test that STREAM messages are filtered out."""
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='STREAM data',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) is False

    def test_filter_text_data(self):
        """Test that text data is allowed through."""
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='This is a text message',
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) is True

    def test_filter_number_data(self):
        """Test that numeric data is allowed through."""
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg=12345,
            args=(),
            exc_info=None
        )
        filter_obj = BinaryFilter()
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for get_logger function."""

    def test_logger_creation(self):
        """Test that logger is created with correct configuration."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            assert logger.name == 'root'
            assert logger.level == logging.DEBUG
            
            # Verify our handlers exist (may be additional handlers from test infra)
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler) and h.baseFilename == log_file]
            console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
            
            assert len(file_handlers) == 1, f"Expected 1 file handler for {log_file}, got {len(file_handlers)}"
            assert len(console_handlers) >= 1, "Expected at least 1 console handler"
        finally:
            os.unlink(log_file)

    def test_file_handler_configuration(self):
        """Test that file handler is properly configured with formatter and filter."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            
            # Find our newly created file handler
            file_handler = None
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler) and handler.baseFilename == log_file:
                    file_handler = handler
                    break
            
            assert file_handler is not None, "File handler not found"
            assert file_handler.formatter is not None
            assert len(file_handler.filters) == 1
            assert isinstance(file_handler.filters[0], BinaryFilter)
        finally:
            os.unlink(log_file)

    def test_console_handler_configuration(self):
        """Test that console handler is properly configured with formatter and filter."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            
            # Find our newly created console handler
            console_handler = None
            for handler in logger.handlers:
                if isinstance(handler, logging.StreamHandler):
                    # Console handler doesn't have baseFilename like file handlers
                    console_handler = handler
                    break
            
            assert console_handler is not None, "Console handler not found"
            assert console_handler.formatter is not None
            assert len(console_handler.filters) == 1
            assert isinstance(console_handler.filters[0], BinaryFilter)
            assert console_handler.level == logging.DEBUG
        finally:
            os.unlink(log_file)

    def test_logger_formatting(self):
        """Test that log messages include the repository URL."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/myorg/myrepo')
            
            # Log a message and check the file content
            logger.info('Test message')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'https://github.com/myorg/myrepo' in content
            assert 'Test message' in content
        finally:
            os.unlink(log_file)

    def test_debug_logging(self):
        """Test that debug messages are logged."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            logger.debug('Debug test message')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'Debug test message' in content
        finally:
            os.unlink(log_file)

    def test_info_logging(self):
        """Test that info messages are logged."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            logger.info('Info test message')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'Info test message' in content
        finally:
            os.unlink(log_file)

    def test_error_logging(self):
        """Test that error messages are logged."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            logger.error('Error test message')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'Error test message' in content
        finally:
            os.unlink(log_file)

    def test_binary_data_not_logged(self):
        """Test that binary data is filtered out from logs."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            logger.debug(b'\x00\x01\x02 binary data')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert b'\x00\x01\x02' not in content.encode()
        finally:
            os.unlink(log_file)

    def test_stream_data_not_logged(self):
        """Test that STREAM messages are filtered out from logs."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            logger.debug('STREAM data')
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'STREAM' not in content
        finally:
            os.unlink(log_file)

    def test_different_repo_urls(self):
        """Test that different repo URLs are properly included in logs."""
        urls = [
            'https://github.com/user1/project1',
            'https://gitlab.com/user2/project2',
            'https://bitbucket.org/user3/project3',
        ]
        
        for url in urls:
            with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
                log_file = tmp.name
            try:
                logger = get_logger(log_file, url)
                logger.info('Test message')
                
                with open(log_file, 'r') as f:
                    content = f.read()
                
                assert url in content
            finally:
                os.unlink(log_file)

    def test_log_file_path(self):
        """Test that logs are written to the specified file path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, 'test.log')
            logger = get_logger(log_file, 'https://github.com/example/repo')
            
            logger.info('Test message')
            
            assert os.path.exists(log_file)
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'Test message' in content

    def test_logger_level(self):
        """Test that logger is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(suffix='.log', delete=False) as tmp:
            log_file = tmp.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            assert logger.level == logging.DEBUG
        finally:
            os.unlink(log_file)
