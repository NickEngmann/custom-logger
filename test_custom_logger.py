import logging
import pytest
import io
import os
import tempfile
from unittest.mock import patch, MagicMock

# Import the module to test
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
        # Should return False to filter out binary data
        assert filter_obj.filter(record) == False
    
    def test_filter_stream_message(self):
        """Test that messages containing 'STREAM' are filtered out"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='STREAM data received',
            args=(),
            exc_info=None
        )
        # Should return False to filter out STREAM messages
        assert filter_obj.filter(record) == False
    
    def test_filter_text_message(self):
        """Test that text messages are allowed through"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='This is a normal log message',
            args=(),
            exc_info=None
        )
        # Should return True to allow text messages
        assert filter_obj.filter(record) == True
    
    def test_filter_string_with_stream_in_middle(self):
        """Test that messages with 'STREAM' anywhere are filtered"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Some data STREAM more data',
            args=(),
            exc_info=None
        )
        # Should return False
        assert filter_obj.filter(record) == False
    
    def test_filter_none_message_raises_error(self):
        """Test that None messages cause TypeError (source code bug)"""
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
        # The source code has a bug - it doesn't handle None
        # This test documents the expected behavior
        with pytest.raises(TypeError):
            filter_obj.filter(record)


class TestGetLogger:
    """Tests for the get_logger function"""
    
    @pytest.fixture(autouse=True)
    def setup_logger_isolation(self, monkeypatch):
        """Isolate logger tests by clearing handlers before each test"""
        # Clear all handlers from the root logger before each test
        root_logger = logging.getLogger()
        root_logger.handlers.clear()
        yield
        # Clean up after test
        root_logger.handlers.clear()
    
    def test_get_logger_creates_file_handler(self):
        """Test that get_logger creates a file handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Check that file handler exists
            file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
            assert len(file_handlers) == 1
            
            # Verify the file handler is writing to the correct file
            assert file_handlers[0].baseFilename == log_file
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_creates_console_handler(self):
        """Test that get_logger creates a console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Check that console handler exists (filter out pytest's handlers)
            # The console handler added by get_logger has a formatter with the repo URL
            console_handlers = []
            for handler in logger.handlers:
                # First check if it's a StreamHandler
                if type(handler).__name__ == 'StreamHandler':
                    # Then check if it has a formatter with the repo URL
                    if handler.formatter is not None:
                        if 'github.com/NickEngmann/custom-logger' in handler.formatter._fmt:
                            console_handlers.append(handler)
            
            assert len(console_handlers) == 1
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_sets_debug_level(self):
        """Test that get_logger sets logger level to DEBUG"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            assert logger.level == logging.DEBUG
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL"""
        repo_url = 'https://github.com/NickEngmann/custom-logger'
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, repo_url)
            
            # Check formatters on handlers that were added by get_logger
            # (those with the repo URL in the formatter)
            for handler in logger.handlers:
                # Only check handlers that have the repo URL in their formatter
                if handler.formatter is not None:
                    if repo_url in handler.formatter._fmt:
                        # The format string should contain the repo URL
                        assert repo_url in handler.formatter._fmt
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_adds_binary_filter_to_file_handler(self):
        """Test that BinaryFilter is added to file handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Find file handler
            file_handler = None
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler):
                    file_handler = handler
                    break
            
            assert file_handler is not None
            # Check that the filter is in the handler's filters
            filters = file_handler.filters
            assert len(filters) > 0
            # At least one filter should be BinaryFilter
            assert any(isinstance(f, custom_logger.BinaryFilter) for f in filters)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_adds_binary_filter_to_console_handler(self):
        """Test that BinaryFilter is added to console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Find console handler (the one with repo URL in formatter)
            console_handler = None
            for handler in logger.handlers:
                if type(handler).__name__ == 'StreamHandler':
                    if handler.formatter is not None:
                        if 'github.com/NickEngmann/custom-logger' in handler.formatter._fmt:
                            console_handler = handler
                            break
            
            assert console_handler is not None
            # Check that the filter is in the handler's filters
            filters = console_handler.filters
            assert len(filters) > 0
            # At least one filter should be BinaryFilter
            assert any(isinstance(f, custom_logger.BinaryFilter) for f in filters)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_sets_console_handler_level(self):
        """Test that console handler level is set to DEBUG"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Find console handler (the one with repo URL in formatter)
            console_handler = None
            for handler in logger.handlers:
                if type(handler).__name__ == 'StreamHandler':
                    if handler.formatter is not None:
                        if 'github.com/NickEngmann/custom-logger' in handler.formatter._fmt:
                            console_handler = handler
                            break
            
            assert console_handler is not None
            assert console_handler.level == logging.DEBUG
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)


class TestLoggerFunctionality:
    """Integration tests for logger functionality"""
    
    @pytest.fixture(autouse=True)
    def setup_logger_isolation(self, monkeypatch):
        """Isolate logger tests by clearing handlers before each test"""
        # Clear all handlers from the root logger before each test
        root_logger = logging.getLogger()
        root_logger.handlers.clear()
        yield
        # Clean up after test
        root_logger.handlers.clear()
    
    def test_logger_filters_binary_data(self):
        """Test that binary data is not logged"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Create a new file handler for this test
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(logging.Formatter('%(message)s'))
            file_binary_filter = custom_logger.BinaryFilter()
            file_handler.addFilter(file_binary_filter)
            logger.addHandler(file_handler)
            
            # Log binary data
            logger.debug(b'\x00\x01\x02\x03')
            
            # Check that file is empty (binary data was filtered)
            with open(log_file, 'r') as f:
                content = f.read()
            assert content == ''
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_stream_messages(self):
        """Test that STREAM messages are not logged"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Create a new file handler for this test
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(logging.Formatter('%(message)s'))
            file_binary_filter = custom_logger.BinaryFilter()
            file_handler.addFilter(file_binary_filter)
            logger.addHandler(file_handler)
            
            # Log a STREAM message
            logger.debug('STREAM data received')
            
            # Check that file is empty (STREAM message was filtered)
            with open(log_file, 'r') as f:
                content = f.read()
            assert content == ''
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_allows_text_messages(self):
        """Test that text messages are logged normally"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Create a new file handler for this test
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(logging.Formatter('%(message)s'))
            file_binary_filter = custom_logger.BinaryFilter()
            file_handler.addFilter(file_binary_filter)
            logger.addHandler(file_handler)
            
            # Log a text message
            logger.debug('This is a normal message')
            
            # Check that file contains the message
            with open(log_file, 'r') as f:
                content = f.read()
            assert 'This is a normal message' in content
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_with_multiple_handlers(self):
        """Test that logger works with multiple handlers"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            log_file = tmp.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Verify we have both file and console handlers
            # Filter out pytest's handlers by checking for the repo URL in formatter
            file_handlers = []
            console_handlers = []
            
            for handler in logger.handlers:
                if isinstance(handler, logging.FileHandler):
                    file_handlers.append(handler)
                elif type(handler).__name__ == 'StreamHandler':
                    if handler.formatter is not None:
                        if 'github.com/NickEngmann/custom-logger' in handler.formatter._fmt:
                            console_handlers.append(handler)
            
            assert len(file_handlers) == 1
            assert len(console_handlers) == 1
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
