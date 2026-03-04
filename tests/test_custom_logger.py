import pytest
import logging
import os
import sys
import tempfile
from unittest.mock import patch, MagicMock

# Import the module to test
import custom_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class"""
    
    def test_filter_bytes_data(self):
        """Test that binary data is filtered out"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg=b'\x00\x01\x02',
            args=(),
            exc_info=None
        )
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
        assert filter_obj.filter(record) == False
    
    def test_filter_text_data(self):
        """Test that text data is allowed through"""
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
        assert filter_obj.filter(record) == True
    
    def test_filter_string_with_stream_in_middle(self):
        """Test that messages containing 'STREAM' anywhere are filtered"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Some text STREAM more text',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) == False
    
    def test_filter_case_sensitive_stream(self):
        """Test that 'STREAM' is case sensitive"""
        filter_obj = custom_logger.BinaryFilter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='stream data',
            args=(),
            exc_info=None
        )
        assert filter_obj.filter(record) == True


class TestGetLogger:
    """Tests for the get_logger function"""
    
    def test_get_logger_creates_file_handler(self):
        """Test that get_logger creates a file handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Check that file handler exists for the specific log file
            file_handlers = [h for h in logger.handlers 
                           if isinstance(h, logging.FileHandler) 
                           and hasattr(h, 'baseFilename')
                           and h.baseFilename == log_file]
            assert len(file_handlers) == 1
            
            # Check that the file handler has the BinaryFilter
            file_handler = file_handlers[0]
            assert len(file_handler.filters) == 1
            assert isinstance(file_handler.filters[0], custom_logger.BinaryFilter)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_creates_console_handler(self):
        """Test that get_logger creates a console handler"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Check that at least one console handler exists with DEBUG level and BinaryFilter
            # (handlers may accumulate across tests since get_logger uses root logger)
            console_handlers = [h for h in logger.handlers 
                               if isinstance(h, logging.StreamHandler)
                               and h.level == logging.DEBUG
                               and len(h.filters) == 1
                               and isinstance(h.filters[0], custom_logger.BinaryFilter)]
            assert len(console_handlers) >= 1
            
            # Check that the console handler has the BinaryFilter
            console_handler = console_handlers[0]
            assert len(console_handler.filters) == 1
            assert isinstance(console_handler.filters[0], custom_logger.BinaryFilter)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_sets_debug_level(self):
        """Test that get_logger sets logger level to DEBUG"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            assert logger.level == logging.DEBUG
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repository URL"""
        repo_url = 'https://github.com/NickEngmann/custom-logger'
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, repo_url)
            
            # Check file handler formatter - find handler for the specific log file
            file_handler = [h for h in logger.handlers 
                           if isinstance(h, logging.FileHandler)
                           and hasattr(h, 'baseFilename')
                           and h.baseFilename == log_file][0]
            formatter = file_handler.formatter
            assert repo_url in formatter._fmt
            
            # Check console handler formatter - look for handler with DEBUG level and BinaryFilter
            console_handler = [h for h in logger.handlers 
                              if isinstance(h, logging.StreamHandler)
                              and h.level == logging.DEBUG
                              and len(h.filters) == 1
                              and isinstance(h.filters[0], custom_logger.BinaryFilter)][0]
            assert repo_url in console_handler.formatter._fmt
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_returns_logger_instance(self):
        """Test that get_logger returns a logger instance"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            assert isinstance(logger, logging.Logger)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)


class TestLoggerFunctionality:
    """Integration tests for logger functionality"""
    
    def test_logger_filters_binary_data(self):
        """Test that binary data is actually filtered when logging"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Clear any existing handlers to avoid interference
            logger.handlers.clear()
            
            # Create new handlers for this test
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(logging.Formatter('%(message)s'))
            file_handler.addFilter(custom_logger.BinaryFilter())
            logger.addHandler(file_handler)
            
            # Log binary data
            logger.info(b'\x00\x01\x02')
            
            # Check that binary data was not written to file
            with open(log_file, 'r') as f:
                content = f.read()
            assert b'\x00\x01\x02'.decode('utf-8', errors='ignore') not in content
            
            logger.removeHandler(file_handler)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_allows_text_data(self):
        """Test that text data is logged normally"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Clear any existing handlers
            logger.handlers.clear()
            
            # Create new handlers
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(logging.Formatter('%(message)s'))
            file_handler.addFilter(custom_logger.BinaryFilter())
            logger.addHandler(file_handler)
            
            # Log text data
            logger.info('This is a test message')
            
            # Check that text data was written to file
            with open(log_file, 'r') as f:
                content = f.read()
            assert 'This is a test message' in content
            
            logger.removeHandler(file_handler)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_stream_messages(self):
        """Test that messages containing 'STREAM' are filtered"""
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            log_file = tmp_file.name
        
        try:
            logger = custom_logger.get_logger(log_file, 'https://github.com/NickEngmann/custom-logger')
            
            # Clear any existing handlers
            logger.handlers.clear()
            
            # Create new handlers
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(logging.Formatter('%(message)s'))
            file_handler.addFilter(custom_logger.BinaryFilter())
            logger.addHandler(file_handler)
            
            # Log STREAM message
            logger.info('STREAM data received')
            
            # Check that STREAM message was not written to file
            with open(log_file, 'r') as f:
                content = f.read()
            assert 'STREAM' not in content
            
            logger.removeHandler(file_handler)
        finally:
            # Clean up
            if os.path.exists(log_file):
                os.unlink(log_file)


class TestEdgeCases:
    """Tests for edge cases"""
    
    def test_filter_empty_bytes(self):
        """Test that empty bytes are filtered"""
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
        assert filter_obj.filter(record) == False
    
    def test_filter_none_message(self):
        """Test that None messages are allowed"""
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
        assert filter_obj.filter(record) == True
    
    def test_filter_int_message(self):
        """Test that integer messages are allowed"""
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
        assert filter_obj.filter(record) == True
    
    def test_filter_dict_message(self):
        """Test that dict messages are allowed"""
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
        assert filter_obj.filter(record) == True


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
