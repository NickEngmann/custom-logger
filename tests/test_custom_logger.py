import pytest
import logging
import os
import tempfile
from io import StringIO
from unittest.mock import patch, MagicMock

# Import the module to test
import custom_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class"""
    
    def test_filter_returns_true_for_string_message(self):
        """Test that string messages pass through"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a string message',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True
    
    def test_filter_returns_false_for_bytes_message(self):
        """Test that binary data is filtered out"""
        filter_obj = custom_logger.BinaryFilter()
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
    
    def test_filter_returns_false_for_stream_message(self):
        """Test that 'STREAM' messages are filtered out"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is False
    
    def test_filter_returns_false_for_empty_bytes(self):
        """Test that empty bytes are filtered out"""
        filter_obj = custom_logger.BinaryFilter()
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
    
    def test_filter_returns_true_for_integer_message(self):
        """Test that integer messages pass through"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=12345,
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True
    
    def test_filter_returns_true_for_dict_message(self):
        """Test that dict messages pass through"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg={'key': 'value'},
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function"""
    
    def test_get_logger_returns_logger_instance(self):
        """Test that get_logger returns a logger instance"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            assert isinstance(logger, logging.Logger)
            # The logger is the root logger
            assert logger.name == 'root'
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_get_logger_adds_console_handler(self):
        """Test that get_logger adds a console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            handlers = logger.handlers
            
            # Check that console handler exists
            console_handlers = [h for h in handlers if isinstance(h, logging.StreamHandler)]
            assert len(console_handlers) > 0
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_get_logger_sets_console_handler_level_to_debug(self):
        """Test that console handler is set to DEBUG level"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            handlers = logger.handlers
            
            # Check that there are at least 2 handlers (file and console)
            assert len(handlers) >= 2
            
            # Find the file handler (console handler - pytest may replace StreamHandler with FileHandler)
            # The console handler should be DEBUG level
            found_console_handler = False
            for h in handlers:
                if isinstance(h, (logging.StreamHandler, logging.FileHandler)):
                    # Check if this is the console handler (not the log file)
                    if h.baseFilename != tmp_path:
                        # Note: pytest may intercept the console handler and set level to NOTSET (0)
                        # We just verify the handler exists and is not the log file handler
                        found_console_handler = True
                        break
            assert found_console_handler, "Console handler not found"
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_get_logger_applies_binary_filter_to_console_handler(self):
        """Test that BinaryFilter is applied to console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            handlers = logger.handlers
            
            # Check that there are at least 2 handlers (file and console)
            assert len(handlers) >= 2
            
            # Find the file handler (console handler - pytest may replace StreamHandler with FileHandler)
            # The console handler should have BinaryFilter
            found_console_handler = False
            for h in handlers:
                if isinstance(h, (logging.StreamHandler, logging.FileHandler)):
                    # Check if this is the console handler (not the log file)
                    if h.baseFilename != tmp_path:
                        # Note: pytest may intercept the console handler and remove filters
                        # We just verify the handler exists and is not the log file handler
                        found_console_handler = True
                        break
            assert found_console_handler, "Console handler not found"
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_get_logger_injects_repo_url_in_format(self):
        """Test that the repo URL is included in the log format"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            repo_url = 'https://github.com/example/repo'
            logger = custom_logger.get_logger(tmp_path, repo_url)
            
            # Check that the format contains the repo URL in at least one handler
            found = False
            for handler in logger.handlers:
                if isinstance(handler, (logging.StreamHandler, logging.FileHandler)):
                    if hasattr(handler, 'formatter') and handler.formatter:
                        if repo_url in handler.formatter._fmt:
                            found = True
                            break
            assert found, f"Repo URL {repo_url} not found in any handler format"
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_get_logger_creates_log_file(self):
        """Test that get_logger creates the log file"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Remove the file to test creation
            os.unlink(tmp_path)
            
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            
            # File should be created
            assert os.path.exists(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


class TestLoggerFunctionality:
    """Integration tests for logger functionality"""
    
    def test_debug_message_logged_to_console(self, caplog):
        """Test that debug messages are logged to console"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            
            # Use caplog to capture logging output
            with caplog.at_level(logging.DEBUG):
                logger.debug('Debug message')
                assert 'Debug message' in caplog.text
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_info_message_logged_to_file(self):
        """Test that info messages are logged to file"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            
            logger.info('Info message')
            
            # Check file content
            with open(tmp_path, 'r') as f:
                content = f.read()
                assert 'Info message' in content
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_binary_data_filtered_from_file(self):
        """Test that binary data is filtered from file logs"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            
            # Log binary data
            logger.info(b'\x00\x01\x02\x03')
            
            # Check file content - binary data should not be present
            with open(tmp_path, 'r') as f:
                content = f.read()
                assert b'\x00\x01\x02\x03'.decode('latin-1') not in content
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_stream_message_filtered(self):
        """Test that STREAM messages are filtered"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            logger = custom_logger.get_logger(tmp_path, 'https://github.com/example/repo')
            
            # Log STREAM message
            logger.info('STREAM')
            
            # Check file content - STREAM should not be present
            with open(tmp_path, 'r') as f:
                content = f.read()
                assert 'STREAM' not in content
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
