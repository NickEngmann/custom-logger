# tests/test_custom_logger.py
import logging
import tempfile
import os
from unittest.mock import MagicMock, patch, call

import pytest

# Import the module under test
from custom_logger import BinaryFilter, get_logger


class TestBinaryFilter:
    def test_filter_rejects_bytes_message(self):
        """BinaryFilter should reject log records with bytes as msg."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg=b"\x89PNG\r\n\x1a\n", args=(), exc_info=None
        )
        assert not filter_obj.filter(record)

    def test_filter_rejects_messages_containing_STREAM(self):
        """BinaryFilter should reject log records whose msg contains 'STREAM'."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="Received STREAM data", args=(), exc_info=None
        )
        assert not filter_obj.filter(record)

    def test_filter_accepts_normal_text_messages(self):
        """BinaryFilter should accept normal string messages."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="This is a normal log message", args=(), exc_info=None
        )
        assert filter_obj.filter(record)

    def test_filter_accepts_non_binary_non_stream_bytes_as_part_of_tuple_args(self):
        """BinaryFilter should only inspect record.msg, not args."""
        filter_obj = BinaryFilter()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="User %s logged in", args=(b"\x00binary",), exc_info=None
        )
        # msg is a string, so it passes
        assert filter_obj.filter(record)


class TestGetLogger:
    @patch("custom_logger.logging.FileHandler")
    @patch("custom_logger.logging.StreamHandler")
    def test_get_logger_creates_handlers_and_formatter(self, mock_stream_handler, mock_file_handler):
        """get_logger should create handlers, attach formatter, and add filters."""
        # Mock handlers to avoid side effects
        mock_file_inst = MagicMock()
        mock_stream_inst = MagicMock()
        mock_file_handler.return_value = mock_file_inst
        mock_stream_handler.return_value = mock_stream_inst

        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            repo_url = "https://github.com/example/repo"
            logger = get_logger(log_file, repo_url)

            # Verify FileHandler was created with correct path
            mock_file_handler.assert_called_once_with(log_file)

            # Verify StreamHandler was created
            mock_stream_handler.assert_called_once()

            # Verify formatter was set on both handlers
            expected_format = f"%(asctime)s - %(levelname)s - {repo_url} - %(message)s"
            # Check that setFormatter was called with a Formatter having that format
            assert mock_file_inst.setFormatter.called
            assert mock_stream_inst.setFormatter.called

            # Verify BinaryFilter was added to both handlers
            assert mock_file_inst.addFilter.called
            assert mock_stream_inst.addFilter.called

            # Verify logger level is DEBUG
            assert logger.level == logging.DEBUG

            # Verify both handlers were added to logger
            assert mock_file_inst in logger.handlers
            assert mock_stream_inst in logger.handlers

    @patch("custom_logger.logging.FileHandler")
    @patch("custom_logger.logging.StreamHandler")
    def test_get_logger_includes_repo_url_in_formatter(self, mock_stream_handler, mock_file_handler):
        """Formatter should embed the repo_url in the log format."""
        mock_file_inst = MagicMock()
        mock_stream_inst = MagicMock()
        mock_file_handler.return_value = mock_file_inst
        mock_stream_handler.return_value = mock_stream_inst

        repo_url = "https://github.com/myorg/myrepo"
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            get_logger(log_file, repo_url)

            # Extract the formatter object passed to setFormatter
            file_formatter_call = mock_file_inst.setFormatter.call_args
            stream_formatter_call = mock_stream_inst.setFormatter.call_args

            # Get the Formatter instance
            file_formatter = file_formatter_call[0][0]
            stream_formatter = stream_formatter_call[0][0]

            # Verify format string contains repo_url
            assert repo_url in file_formatter._fmt
            assert repo_url in stream_formatter._fmt

    @patch("custom_logger.logging.FileHandler")
    @patch("custom_logger.logging.StreamHandler")
    def test_get_logger_returns_logger_with_correct_name(self, mock_stream_handler, mock_file_handler):
        """get_logger should return the root logger (name '')."""
        mock_file_handler.return_value = MagicMock()
        mock_stream_handler.return_value = MagicMock()

        with tempfile.TemporaryDirectory() as tmpdir:
            logger = get_logger(os.path.join(tmpdir, "test.log"), "https://example.com")
            assert logger.name == "root" or logger.name == ""

    @patch("custom_logger.logging.FileHandler")
    @patch("custom_logger.logging.StreamHandler")
    def test_get_logger_sets_console_handler_level_to_debug(self, mock_stream_handler, mock_file_handler):
        """Console handler should be set to DEBUG level."""
        mock_stream_inst = MagicMock()
        mock_stream_handler.return_value = mock_stream_inst

        with tempfile.TemporaryDirectory() as tmpdir:
            get_logger(os.path.join(tmpdir, "test.log"), "https://example.com")
            # Verify setLevel was called with DEBUG on console handler
            mock_stream_inst.setLevel.assert_called_once_with(logging.DEBUG)