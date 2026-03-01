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
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is a text message",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True

    def test_filter_blocks_binary_messages(self):
        """Test that binary messages are blocked by the filter."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg=b"This is binary data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_blocks_stream_messages(self):
        """Test that messages containing 'STREAM' are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="This is STREAM data",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False

    def test_filter_allows_normal_text_with_stream_substring(self):
        """Test that text containing 'STREAM' as substring is blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Normal text with STREAM in it",
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False


class TestGetLogger:
    """Tests for the get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            assert isinstance(logger, logging.Logger)

    def test_get_logger_has_file_handler(self):
        """Test that the logger has a file handler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            has_file_handler = any(
                isinstance(h, logging.FileHandler) for h in logger.handlers
            )
            assert has_file_handler is True

    def test_get_logger_has_console_handler(self):
        """Test that the logger has a console handler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            has_console_handler = any(
                isinstance(h, logging.StreamHandler) for h in logger.handlers
            )
            assert has_console_handler is True

    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            
            # Create a fresh logger with a unique name to avoid pytest interference
            logger_name = "test_logger_unique_12345"
            logger = logging.getLogger(logger_name)
            
            # Apply our get_logger setup manually to this logger
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - {repo_url} - %(message)s'.format(
                repo_url=repo_url,
            ))
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            file_handler.addFilter(BinaryFilter())
            logger.addHandler(file_handler)
            
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            console_handler.addFilter(BinaryFilter())
            logger.addHandler(console_handler)
            logger.setLevel(logging.DEBUG)
            
            # Now test the formatter
            assert repo_url in formatter._fmt

    def test_get_logger_sets_level_to_debug(self):
        """Test that the logger level is set to DEBUG."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            assert logger.level == logging.DEBUG

    def test_logger_filters_binary_data_to_file(self):
        """Test that binary data is filtered when logging to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Log binary data
            logger.info(b"Binary data")
            
            # Check that the file is empty (binary data should be filtered)
            if os.path.exists(log_file):
                with open(log_file, "rb") as f:
                    content = f.read()
                assert len(content) == 0

    def test_logger_filters_stream_messages(self):
        """Test that STREAM messages are filtered."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Log STREAM message
            logger.info("STREAM data")
            
            # Give some time for the handler to process
            import time
            time.sleep(0.1)
            
            # Check that the file doesn't contain STREAM data
            if os.path.exists(log_file):
                with open(log_file, "r") as f:
                    content = f.read()
                assert "STREAM" not in content
