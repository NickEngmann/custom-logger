# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""
    
    def test_filter_allows_text_messages(self):
        """Test that text messages are allowed through."""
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
    
    def test_filter_blocks_bytes_messages(self):
        """Test that bytes messages are filtered out."""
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
        """Test that messages containing 'STREAM' are filtered out."""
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
    
    def test_filter_allows_messages_with_stream_substring(self):
        """Test that messages with 'STREAM' anywhere in the text are blocked."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="STREAM_START: some data",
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
        """Test that the formatter includes the repo_url in log output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Log a test message
            logger.info("Test message")
            
            # Check that the log file contains the repo_url
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert repo_url in content
    
    def test_logger_writes_to_file(self):
        """Test that the logger writes messages to the log file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Log a test message
            logger.info("Test message")
            
            # Check that the file was created and contains the message
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert "Test message" in content
    
    def test_logger_filters_binary_data(self):
        """Test that binary data is filtered out and not logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Log a binary message
            logger.info(b"Binary data")
            
            # Check that the file doesn't contain binary data
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                # Binary data should be filtered out
                assert b"Binary data" not in content.encode()
    
    def test_logger_filters_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered out."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/test/repo"
            logger = get_logger(log_file, repo_url)
            
            # Log a STREAM message
            logger.info("STREAM: some data")
            
            # Check that the file doesn't contain the STREAM message
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert "STREAM" not in content


class TestIntegration:
    """Integration tests for the custom logger."""
    
    def test_full_logger_workflow(self):
        """Test a complete workflow with the custom logger."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "integration.log")
            repo_url = "https://github.com/NickEngmann/custom-logger"
            logger = get_logger(log_file, repo_url)
            
            # Log various types of messages
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            logger.critical("Critical message")
            
            # Log filtered messages
            logger.info(b"Binary should be filtered")
            logger.info("STREAM: should be filtered")
            
            # Verify the log file contains expected messages
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                
                # Check for expected messages
                assert "Debug message" in content
                assert "Info message" in content
                assert "Warning message" in content
                assert "Error message" in content
                assert "Critical message" in content
                
                # Check that repo_url is in the format
                assert repo_url in content
                
                # Check that filtered messages are not present
                assert "Binary should be filtered" not in content
                assert "STREAM: should be filtered" not in content
