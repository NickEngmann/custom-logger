# test_custom_logger.py
import logging
import io
import sys
from custom_logger import get_logger, BinaryFilter

def test_binary_filter_with_bytes():
    """Test that BinaryFilter properly handles bytes messages"""
    logger = logging.getLogger("test")
    logger.setLevel(logging.DEBUG)
    
    # Add a handler
    handler = logging.StreamHandler()
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    
    # Add BinaryFilter
    filter = BinaryFilter()
    handler.addFilter(filter)
    
    # Test with bytes message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg=b"binary data",
        args=(),
        exc_info=None
    )
    
    result = filter.filter(record)
    # Should return False to filter out binary data
    assert result == False, "BinaryFilter should filter out bytes messages"
    
def test_binary_filter_with_stream():
    """Test that BinaryFilter filters out STREAM messages"""
    logger = logging.getLogger("test")
    logger.setLevel(logging.DEBUG)
    
    handler = logging.StreamHandler()
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    
    filter = BinaryFilter()
    handler.addFilter(filter)
    
    # Test with string containing STREAM
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is a STREAM message",
        args=(),
        exc_info=None
    )
    
    result = filter.filter(record)
    assert result == False, "BinaryFilter should filter out STREAM messages"
    
def test_binary_filter_with_normal_message():
    """Test that BinaryFilter allows normal messages through"""
    logger = logging.getLogger("test")
    logger.setLevel(logging.DEBUG)
    
    handler = logging.StreamHandler()
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    
    filter = BinaryFilter()
    handler.addFilter(filter)
    
    # Test with normal string message
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="This is a normal message",
        args=(),
        exc_info=None
    )
    
    result = filter.filter(record)
    assert result == True, "BinaryFilter should allow normal messages through"

if __name__ == "__main__":
    test_binary_filter_with_bytes()
    print("test_binary_filter_with_bytes passed")
    
    test_binary_filter_with_stream()
    print("test_binary_filter_with_stream passed")
    
    test_binary_filter_with_normal_message()
    print("test_binary_filter_with_normal_message passed")
    
    print("All tests passed!")
