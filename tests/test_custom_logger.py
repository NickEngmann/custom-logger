import logging
import pytest
import io
import os
import tempfile
from unittest.mock import patch, MagicMock

# Import the module under test
import custom_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class"""
    
    def test_filter_bytes_data(self):
        """Test that binary data (bytes) is filtered out"""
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
        # Binary data should be filtered (return False)
        assert filter_obj.filter(record) == False
    
    def test_filter_stream_in_message(self):
        """Test that messages containing 'STREAM' are filtered out"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a STREAM message',
            args=(),
            exc_info=None
        )
        # Messages with 'STREAM' should be filtered
        assert filter_obj.filter(record) == False
    
    def test_filter_normal_string(self):
        """Test that normal string messages pass through"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a normal message',
            args=(),
            exc_info=None
        )
        # Normal strings should pass through
        assert filter_obj.filter(record) == True
    
    def test_filter_integer_message(self):
        """Test that integer messages pass through"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Value: %d',
            args=(42,),
            exc_info=None
        )
        # Integer messages should pass through
        assert filter_obj.filter(record) == True
    
    def test_filter_none_message_raises_error(self):
        """Test that None messages cause TypeError (source code limitation)"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=None,
            args=(),
            exc_info=None
        )
        # None messages will cause TypeError in the current implementation
        with pytest.raises(TypeError):
            filter_obj.filter(record)


class TestGetLogger:
    """Tests for the get_logger function"""
    
    @pytest.fixture(autouse=True)
    def setup_logging(self, caplog):
        """Setup to handle pytest's logging injection"""
        caplog.set_level(logging.DEBUG)
    
    def test_get_logger_returns_logger_instance(self):
        """Test that get_logger returns a logger instance"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            assert isinstance(logger, logging.Logger)
            # Note: get_logger uses root logger, so name will be 'root'
            assert logger.name == 'root'
        finally:
            os.unlink(log_file)
    
    def test_get_logger_adds_file_handler(self):
        """Test that get_logger adds a file handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            # Check that file handler was added (filter out pytest's handlers)
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler) and h.baseFilename == log_file]
            assert len(file_handlers) == 1
        finally:
            os.unlink(log_file)
    
    def test_get_logger_adds_console_handler(self):
        """Test that get_logger adds a console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            # Check that console handler was added
            console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
            assert len(console_handlers) >= 1
        finally:
            os.unlink(log_file)
    
    def test_get_logger_file_handler_level_is_notset(self):
        """Test that file handler level is NOTSET (default behavior)"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            # Find our file handler by filename
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler) and h.baseFilename == log_file]
            assert len(file_handlers) == 1
            # File handler level is NOTSET (0) - inherits from logger
            assert file_handlers[0].level == logging.NOTSET
        finally:
            os.unlink(log_file)
    
    def test_get_logger_console_handler_level_is_debug(self):
        """Test that console handler is set to DEBUG level"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            # Find our console handler (not pytest's)
            console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
            assert len(console_handlers) >= 1
            # At least one console handler should be DEBUG level
            assert any(h.level == logging.DEBUG for h in console_handlers)
        finally:
            os.unlink(log_file)
    
    def test_get_logger_sets_binary_filter_on_handlers(self):
        """Test that BinaryFilter is applied to both handlers"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            # Check that our handlers have BinaryFilter
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler) and h.baseFilename == log_file]
            console_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
            
            # File handler should have BinaryFilter
            assert len(file_handlers) == 1
            assert len(file_handlers[0].filters) == 1
            assert isinstance(file_handlers[0].filters[0], custom_logger.BinaryFilter)
            
            # Console handler should have BinaryFilter
            assert len(console_handlers) >= 1
            assert any(len(h.filters) == 1 and isinstance(h.filters[0], custom_logger.BinaryFilter) for h in console_handlers)
        finally:
            os.unlink(log_file)
    
    def test_get_logger_with_custom_repo_url(self):
        """Test that custom repo URL is used in formatter"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            custom_url = 'https://custom.repo.example.com/project'
            logger = custom_logger.get_logger(log_file, custom_url)
            
            # Check the formatter has the custom URL
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler) and h.baseFilename == log_file]
            assert len(file_handlers) == 1
            formatter = file_handlers[0].formatter
            assert formatter is not None
            # The formatter should contain the repo URL
            assert custom_url in formatter._fmt
        finally:
            os.unlink(log_file)
    
    def test_get_logger_none_repo_url(self):
        """Test that None repo URL results in 'None' in formatter"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, None)
            
            # Check the formatter has 'None' when repo_url is None
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler) and h.baseFilename == log_file]
            assert len(file_handlers) == 1
            formatter = file_handlers[0].formatter
            assert formatter is not None
            # When repo_url is None, the formatter shows 'None'
            assert 'None' in formatter._fmt
        finally:
            os.unlink(log_file)


class TestLoggerFunctionality:
    """Integration tests for logger functionality"""
    
    def test_logger_filters_binary_data(self):
        """Test that binary data is filtered from logs"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Capture log output
            log_capture = io.StringIO()
            handler = logging.StreamHandler(log_capture)
            handler.setFormatter(logging.Formatter('%(message)s'))
            # Add BinaryFilter to this handler
            handler.addFilter(custom_logger.BinaryFilter())
            logger.addHandler(handler)
            
            # Log binary data
            logger.info(b'\x00\x01\x02')
            
            # Binary data should be filtered
            log_output = log_capture.getvalue()
            assert b'\x00\x01\x02' not in log_output.encode()
            
            logger.removeHandler(handler)
        finally:
            os.unlink(log_file)
    
    def test_logger_filters_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Capture log output
            log_capture = io.StringIO()
            handler = logging.StreamHandler(log_capture)
            handler.setFormatter(logging.Formatter('%(message)s'))
            # Add BinaryFilter to this handler
            handler.addFilter(custom_logger.BinaryFilter())
            logger.addHandler(handler)
            
            # Log message with STREAM
            logger.info('This is a STREAM message')
            
            # STREAM message should be filtered
            log_output = log_capture.getvalue()
            assert 'STREAM' not in log_output
            
            logger.removeHandler(handler)
        finally:
            os.unlink(log_file)
    
    def test_logger_allows_normal_messages(self):
        """Test that normal messages are logged"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Capture log output
            log_capture = io.StringIO()
            handler = logging.StreamHandler(log_capture)
            handler.setFormatter(logging.Formatter('%(message)s'))
            # Add BinaryFilter to this handler
            handler.addFilter(custom_logger.BinaryFilter())
            logger.addHandler(handler)
            
            # Log normal message
            logger.info('Normal log message')
            
            # Normal message should appear
            log_output = log_capture.getvalue()
            assert 'Normal log message' in log_output
            
            logger.removeHandler(handler)
        finally:
            os.unlink(log_file)
    
    def test_logger_writes_to_file(self):
        """Test that logger writes to the specified file"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Log a message
            logger.info('Test message for file logging')
            
            # Check that file was created and has content
            assert os.path.exists(log_file)
            with open(log_file, 'r') as f:
                content = f.read()
                assert 'Test message for file logging' in content
        finally:
            os.unlink(log_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
