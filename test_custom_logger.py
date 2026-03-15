# test_custom_logger.py
"""Comprehensive tests for the custom_logger module."""
import logging
import pytest
import os
import tempfile
from io import StringIO

from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""
    
    def test_filter_skips_bytes_messages(self):
        """Test that BinaryFilter filters out bytes messages."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02\x03',
            args=(),
            exc_info=None
        )
        filter_instance = BinaryFilter()
        assert filter_instance.filter(record) is False
    
    def test_filter_skips_stream_messages(self):
        """Test that BinaryFilter filters out messages containing 'STREAM'."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM data received',
            args=(),
            exc_info=None
        )
        filter_instance = BinaryFilter()
        assert filter_instance.filter(record) is False
    
    def test_filter_allows_string_messages(self):
        """Test that BinaryFilter allows regular string messages."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a normal log message',
            args=(),
            exc_info=None
        )
        filter_instance = BinaryFilter()
        assert filter_instance.filter(record) is True
    
    def test_filter_allows_formatted_messages(self):
        """Test that BinaryFilter allows formatted string messages."""
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Error: %s occurred',
            args=('connection failed',),
            exc_info=None
        )
        filter_instance = BinaryFilter()
        assert filter_instance.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""
    
    def test_get_logger_creates_logger_instance(self):
        """Test that get_logger returns a logger instance."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            assert logger is not None
            assert isinstance(logger, logging.Logger)
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_sets_log_level_to_debug(self):
        """Test that get_logger sets log level to DEBUG."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            assert logger.level == logging.DEBUG
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_adds_file_handler(self):
        """Test that get_logger adds a file handler."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) > 0
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_adds_console_handler(self):
        """Test that get_logger adds a console handler."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
            assert len(console_handlers) > 0
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_format(self):
        """Test that the logger formatter includes the repo URL."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        expected_repo_url = 'https://github.com/example/repo'
        try:
            logger = get_logger(log_file, expected_repo_url)
            # Write a test message and verify it appears in file with URL
            logger.info('Format test message')
            
            import time
            time.sleep(0.1)
            
            # Verify URL and message appear in log file
            with open(log_file, 'r') as f:
                content = f.read()
                assert expected_repo_url in content
                assert 'Format test message' in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_writes_text_messages_to_file(self):
        """Test that logger writes text messages to the log file."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            test_message = 'Test log message'
            logger.info(test_message)
            
            # Wait a moment for file I/O
            import time
            time.sleep(0.1)
            
            # Check that message was written to file
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert test_message in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_bytes_from_file(self):
        """Test that BinaryFilter prevents bytes from being written to file."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            binary_data = b'\x00\x01\x02\x03\x04'
            logger.info(binary_data)
            
            # Wait for file I/O
            import time
            time.sleep(0.1)
            
            # Read file content
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    content = f.read()
                    # Bytes should not appear in the log
                    assert binary_data.decode('utf-8', errors='ignore') not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_stream_from_file(self):
        """Test that BinaryFilter prevents STREAM messages from being written to file."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            stream_message = 'STREAM data received'
            logger.info(stream_message)
            
            # Wait for file I/O
            import time
            time.sleep(0.1)
            
            # Read file content
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    content = f.read()
                    # STREAM messages should not appear
                    assert 'STREAM' not in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_injects_repo_url_in_messages(self):
        """Test that repo URL is injected into all log messages."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            repo_url = 'https://github.com/example/project'
            logger = get_logger(log_file, repo_url)
            test_message = 'Application started'
            logger.info(test_message)
            
            # Wait for file I/O
            import time
            time.sleep(0.1)
            
            # Verify repo URL appears in log file
            with open(log_file, 'r') as f:
                content = f.read()
                assert repo_url in content
                assert test_message in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_different_repo_urls_produce_different_format(self):
        """Test that different repo URLs result in different log output."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file1 = f.name
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file2 = f.name
        try:
            url1 = 'https://github.com/repo1'
            url2 = 'https://github.com/repo2'
            
            logger1 = get_logger(log_file1, url1)
            logger2 = get_logger(log_file2, url2)
            
            logger1.info('test message')
            logger2.info('test message')
            
            import time
            time.sleep(0.1)
            
            with open(log_file1, 'r') as f:
                content1 = f.read()
            with open(log_file2, 'r') as f:
                content2 = f.read()
            
            assert url1 in content1
            assert url2 in content2
        finally:
            if os.path.exists(log_file1):
                os.unlink(log_file1)
            if os.path.exists(log_file2):
                os.unlink(log_file2)
    
    def test_logger_handles_multiple_log_levels(self):
        """Test that logger works with different log levels."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as f:
            log_file = f.name
        try:
            logger = get_logger(log_file, 'https://github.com/example/repo')
            
            logger.debug('Debug message')
            logger.info('Info message')
            logger.warning('Warning message')
            logger.error('Error message')
            logger.critical('Critical message')
            
            import time
            time.sleep(0.1)
            
            with open(log_file, 'r') as f:
                content = f.read()
            
            assert 'Debug message' in content
            assert 'Info message' in content
            assert 'Warning message' in content
            assert 'Error message' in content
            assert 'Critical message' in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
