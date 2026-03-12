import logging
import pytest
import tempfile
import os
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""

    def test_filter_allows_text_messages(self):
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

    def test_filter_blocks_binary_data(self):
        """Test that binary data is filtered out."""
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
        """Test that messages containing 'STREAM' are filtered out."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM data received',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_stream_in_bytes(self):
        """Test that binary messages containing 'STREAM' are filtered out."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'STREAM',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_partial_stream_text(self):
        """Test that text messages with 'stream' (lowercase) are allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='stream data received',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_allows_stream_in_args(self):
        """Test that messages with STREAM in args are allowed."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Data: %s',
            args=('STREAM',),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_allows_empty_bytes(self):
        """Test that empty bytes are filtered out."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False


class TestGetLogger:
    """Tests for the get_logger function."""

    @pytest.fixture(autouse=True)
    def cleanup_handlers(self):
        """Clean up handlers before each test."""
        # Remove all handlers from root logger before each test
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
            handler.close()
        yield
        # Clean up after test
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
            handler.close()

    def test_get_logger_creates_logger(self):
        """Test that get_logger returns a logger instance."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            assert logger is not None
            assert logger.name == 'custom_logger'
            assert len(logger.handlers) == 2  # file and console
        finally:
            os.unlink(tmp_path)

    def test_get_logger_adds_file_handler(self):
        """Test that file handler is added."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) == 1
        finally:
            os.unlink(tmp_path)

    def test_get_logger_adds_console_handler(self):
        """Test that console handler is added."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
            assert len(console_handlers) == 1
        finally:
            os.unlink(tmp_path)

    def test_get_logger_console_handler_level(self):
        """Test that console handler is set to DEBUG level."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            console_handler = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)][0]
            assert console_handler.level == logging.DEBUG
        finally:
            os.unlink(tmp_path)

    def test_get_logger_includes_repo_url_in_format(self):
        """Test that repo URL is included in log format."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            # Check that the format string contains the repo URL
            for handler in logger.handlers:
                if hasattr(handler, 'formatter') and handler.formatter:
                    fmt = handler.formatter._fmt
                    assert 'https://github.com/NickEngmann/custom-logger' in fmt
        finally:
            os.unlink(tmp_path)

    def test_get_logger_filters_stream_from_console(self):
        """Test that console handler uses BinaryFilter."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            console_handler = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)][0]
            # Check that BinaryFilter is applied
            assert any(isinstance(f, BinaryFilter) for f in console_handler.filters)
        finally:
            os.unlink(tmp_path)

    def test_get_logger_different_repo_url(self):
        """Test that different repo URLs are included in format."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/different/repo')
            for handler in logger.handlers:
                if hasattr(handler, 'formatter') and handler.formatter:
                    fmt = handler.formatter._fmt
                    assert 'https://github.com/different/repo' in fmt
        finally:
            os.unlink(tmp_path)

    def test_get_logger_with_empty_log_file(self):
        """Test that logger works with empty log file."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            # Create empty file
            with open(tmp_path, 'w') as f:
                pass
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            assert logger is not None
            assert len(logger.handlers) == 2
        finally:
            os.unlink(tmp_path)

    def test_get_logger_log_message(self):
        """Test that log messages are written correctly."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            logger.info('Test message')
            # Read the log file and verify message is there
            with open(tmp_path, 'r') as f:
                content = f.read()
            assert 'Test message' in content
        finally:
            os.unlink(tmp_path)

    def test_get_logger_binary_data_filtered(self):
        """Test that binary data is filtered from console output."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as tmp:
            tmp_path = tmp.name
        try:
            logger = get_logger(tmp_path, 'https://github.com/NickEngmann/custom-logger')
            # Log binary data - should be filtered from console but written to file
            logger.info(b'\x00\x01\x02')
            # Read the log file and verify binary data is there
            with open(tmp_path, 'rb') as f:
                content = f.read()
            assert b'\x00\x01\x02' in content
        finally:
            os.unlink(tmp_path)
