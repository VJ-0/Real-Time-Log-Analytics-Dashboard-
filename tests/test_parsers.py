"""Tests for parsers."""
import pytest
from datetime import datetime
from src.parsers.base import LogEntry
from src.parsers.json_parser import JSONParser
from src.parsers.apache_parser import ApacheParser
from src.parsers.nginx_parser import NginxParser
from src.parsers.generic_parser import GenericParser


class TestJSONParser:
    """Test JSON parser."""

    def test_parse_json_log(self):
        """Test parsing valid JSON log."""
        parser = JSONParser("test-service")
        log = '{"timestamp": "2024-01-01T12:00:00Z", "level": "ERROR", "message": "Test error"}'
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.level == "ERROR"
        assert result.message == "Test error"
        assert result.service == "test-service"

    def test_parse_json_with_metadata(self):
        """Test parsing JSON with optional fields."""
        parser = JSONParser("test-service")
        log = '{"timestamp": "2024-01-01T12:00:00Z", "level": "INFO", "message": "Request", "ip_address": "192.168.1.1", "status_code": 200, "response_time": 123.5}'
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.ip_address == "192.168.1.1"
        assert result.status_code == 200
        assert result.response_time == 123.5

    def test_invalid_json(self):
        """Test parsing invalid JSON."""
        parser = JSONParser("test-service")
        log = '{invalid json'
        
        result = parser.parse(log)
        
        assert result is None


class TestApacheParser:
    """Test Apache log parser."""

    def test_parse_apache_log(self):
        """Test parsing Apache Combined log format."""
        parser = ApacheParser("test-service")
        log = '127.0.0.1 - user [01/Jan/2024:12:00:00 +0000] "GET /path HTTP/1.1" 200 1024 "-" "Mozilla/5.0"'
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.ip_address == "127.0.0.1"
        assert result.endpoint == "/path"
        assert result.http_method == "GET"
        assert result.status_code == 200

    def test_apache_error_status(self):
        """Test Apache log with error status."""
        parser = ApacheParser("test-service")
        log = '10.0.0.1 - admin [01/Jan/2024:12:00:00 +0000] "POST /api/users HTTP/1.1" 500 512 "-" "curl/7.68.0"'
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.level == "ERROR"
        assert result.status_code == 500


class TestNginxParser:
    """Test Nginx log parser."""

    def test_parse_nginx_log(self):
        """Test parsing Nginx log format."""
        parser = NginxParser("test-service")
        log = '127.0.0.1 - - [01/Jan/2024:12:00:00 +0000] "GET /path HTTP/1.1" 200 1024 "-" "Mozilla/5.0" 0.123'
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.ip_address == "127.0.0.1"
        assert result.endpoint == "/path"
        assert result.response_time == 123.0  # Converted to ms

    def test_nginx_with_errors(self):
        """Test Nginx log with 4xx error."""
        parser = NginxParser("test-service")
        log = '10.0.0.1 - - [01/Jan/2024:12:00:00 +0000] "DELETE /api/resource HTTP/1.1" 404 0 "-" "python-requests/2.28.0" 0.05'
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.level == "WARNING"
        assert result.status_code == 404


class TestGenericParser:
    """Test generic parser."""

    def test_parse_generic_log(self):
        """Test parsing generic log line."""
        parser = GenericParser("test-service")
        log = "2024-01-01 12:00:00 ERROR Connection timeout from 192.168.1.100"
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.level == "ERROR"
        assert result.ip_address == "192.168.1.100"

    def test_generic_with_http(self):
        """Test generic parser extracting HTTP info."""
        parser = GenericParser("test-service")
        log = "2024-01-01T12:00:00Z GET /api/users 200 response_time:125ms"
        
        result = parser.parse(log)
        
        assert result is not None
        assert result.endpoint == "/api/users"
        assert result.status_code == 200


class TestLogEntryDataclass:
    """Test LogEntry dataclass."""

    def test_log_entry_is_error(self):
        """Test is_error property."""
        error_entry = LogEntry(
            timestamp=datetime.now(),
            service="test",
            level="ERROR",
            message="Error",
            raw_content="error log",
        )
        
        assert error_entry.is_error is True

    def test_log_entry_not_error(self):
        """Test is_error on non-error log."""
        info_entry = LogEntry(
            timestamp=datetime.now(),
            service="test",
            level="INFO",
            message="Info",
            raw_content="info log",
        )
        
        assert info_entry.is_error is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
