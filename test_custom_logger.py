# test_custom_logger.py
import logging
import tempfile
import os
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    """Tests for the BinaryFilter class."""
    
    def test_filter_blocks_bytes(self):
        """Test that BinaryFilter blocks bytes messages."""
        filter_obj = BinaryFilter()
        
        # Create a log record with bytes message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg=b'binary data',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False
    
    def test_filter_blocks_stream_messages(self):
        """Test that BinaryFilter blocks messages containing 'STREAM'."""
        filter_obj = BinaryFilter()
        
        # Create a log record with STREAM in message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is STREAM data',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is False
    
    def test_filter_allows_text_messages(self):
        """Test that BinaryFilter allows regular text messages."""
        filter_obj = BinaryFilter()
        
        # Create a log record with regular text message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='This is a regular text message',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True
    
    def test_filter_allows_empty_string(self):
        """Test that BinaryFilter allows empty string messages."""
        filter_obj = BinaryFilter()
        
        # Create a log record with empty string message
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='',
            lineno=0,
            msg='',
            args=(),
            exc_info=None
        )
        
        assert filter_obj.filter(record) is True


class TestGetLogger:
    """Tests for the get_logger function."""
    
    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a logging.Logger instance."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            assert isinstance(logger, logging.Logger)
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_has_file_handler(self):
        """Test that get_logger adds a file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Check that logger has handlers
            assert len(logger.handlers) >= 1
            
            # Check for FileHandler
            has_file_handler = any(isinstance(h, logging.FileHandler) for h in logger.handlers)
            assert has_file_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_has_console_handler(self):
        """Test that get_logger adds a console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Check that logger has handlers
            assert len(logger.handlers) >= 1
            
            # Check for StreamHandler (console)
            has_console_handler = any(isinstance(h, logging.StreamHandler) for h in logger.handlers)
            assert has_console_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_applies_binary_filter_to_file_handler(self):
        """Test that BinaryFilter is applied to file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Find file handler
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler):
                    file_handler = h
                    break
            
            assert file_handler is not None
            assert len(file_handler.filters) >= 1
            
            # Check that BinaryFilter is in the filters
            has_binary_filter = any(isinstance(f, BinaryFilter) for f in file_handler.filters)
            assert has_binary_filter is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_applies_binary_filter_to_console_handler(self):
        """Test that BinaryFilter is applied to console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Find console handler
            console_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.StreamHandler):
                    console_handler = h
                    break
            
            assert console_handler is not None
            assert len(console_handler.filters) >= 1
            
            # Check that BinaryFilter is in the filters
            has_binary_filter = any(isinstance(f, BinaryFilter) for f in console_handler.filters)
            assert has_binary_filter is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        repo_url = 'https://github.com/test/repo'
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, repo_url)
            
            # Find a handler to check its formatter
            handler = None
            for h in logger.handlers:
                if isinstance(h, (logging.FileHandler, logging.StreamHandler)):
                    handler = h
                    break
            
            assert handler is not None
            formatter = handler.formatter
            
            # Check that the formatter's format string contains the repo URL
            assert repo_url in formatter._fmt
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_has_file_handler(self):
        """Test that get_logger adds a file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Check that logger has handlers
            assert len(logger.handlers) >= 1
            
            # Check for FileHandler
            has_file_handler = any(isinstance(h, logging.FileHandler) for h in logger.handlers)
            assert has_file_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_has_console_handler(self):
        """Test that get_logger adds a console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Check that logger has handlers
            assert len(logger.handlers) >= 1
            
            # Check for StreamHandler (console)
            has_console_handler = any(isinstance(h, logging.StreamHandler) for h in logger.handlers)
            assert has_console_handler is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_applies_binary_filter_to_file_handler(self):
        """Test that BinaryFilter is applied to file handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Find file handler
            file_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.FileHandler):
                    file_handler = h
                    break
            
            assert file_handler is not None
            assert len(file_handler.filters) >= 1
            
            # Check that BinaryFilter is in the filters
            has_binary_filter = any(isinstance(f, BinaryFilter) for f in file_handler.filters)
            assert has_binary_filter is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_applies_binary_filter_to_console_handler(self):
        """Test that BinaryFilter is applied to console handler."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            
            # Find console handler
            console_handler = None
            for h in logger.handlers:
                if isinstance(h, logging.StreamHandler):
                    console_handler = h
                    break
            
            assert console_handler is not None
            assert len(console_handler.filters) >= 1
            
            # Check that BinaryFilter is in the filters
            has_binary_filter = any(isinstance(f, BinaryFilter) for f in console_handler.filters)
            assert has_binary_filter is True
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_get_logger_includes_repo_url_in_formatter(self):
        """Test that the formatter includes the repo URL."""
        repo_url = 'https://github.com/test/repo'
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, repo_url)
            
            # Find a handler to check its formatter
            handler = None
            for h in logger.handlers:
                if isinstance(h, (logging.FileHandler, logging.StreamHandler)):
                    handler = h
                    break
            
            assert handler is not None
            formatter = handler.formatter
            
            # Check that the formatter's format string contains the repo URL
            assert repo_url in formatter._fmt
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_binary_data(self):
        """Test that the logger actually filters out binary data."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            logger.setLevel(logging.DEBUG)
            
            # Log binary data (should be filtered out)
            logger.info(b'binary data')
            
            # Log regular text (should be logged)
            logger.info('regular text message')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Binary data should not be in the log
            assert b'binary data'.decode() not in content
            # Regular text should be in the log
            assert 'regular text message' in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)
    
    def test_logger_filters_stream_messages(self):
        """Test that the logger filters out messages containing 'STREAM'."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as tmp:
            log_file = tmp.name
        
        try:
            logger = get_logger(log_file, 'https://github.com/test/repo')
            logger.setLevel(logging.DEBUG)
            
            # Log STREAM message (should be filtered out)
            logger.info('This is STREAM data')
            
            # Log regular text (should be logged)
            logger.info('regular text message')
            
            # Read the log file
            with open(log_file, 'r') as f:
                content = f.read()
            
            # STREAM message should not be in the log
            assert 'STREAM' not in content
            # Regular text should be in the log
            assert 'regular text message' in content
        finally:
            if os.path.exists(log_file):
                os.unlink(log_file)


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
