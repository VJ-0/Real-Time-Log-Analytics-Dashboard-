"""Generic log parser for unstructured logs."""
import re
from datetime import datetime
from typing import Optional
from .base import BaseParser, LogEntry


class GenericParser(BaseParser):
    """Parse generic/unstructured log lines."""

    def can_parse(self, raw_content: str) -> bool:
        """Generic parser can always attempt to parse."""
        return True

    def parse(self, raw_content: str) -> Optional[LogEntry]:
        """
        Parse a generic log line.
        
        Args:
            raw_content: Generic log line
            
        Returns:
            Parsed LogEntry
        """
        try:
            # Try to extract timestamp
            timestamp = datetime.now()
            ts_pattern = r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}'
            ts_match = re.search(ts_pattern, raw_content)
            if ts_match:
                timestamp = self.parse_timestamp(ts_match.group())
            
            # Try to extract log level
            level = "INFO"
            level_pattern = r'\b(DEBUG|INFO|WARN|ERROR|CRITICAL|FATAL)\b'
            level_match = re.search(level_pattern, raw_content, re.IGNORECASE)
            if level_match:
                level = self.infer_severity(level_match.group())
            
            # Try to extract IP address
            ip_address = None
            ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
            ip_match = re.search(ip_pattern, raw_content)
            if ip_match:
                ip_address = ip_match.group()
            
            # Try to extract endpoint/path
            endpoint = None
            endpoint_pattern = r'\b(?:GET|POST|PUT|DELETE|PATCH)\s+(/[^\s]*)'
            endpoint_match = re.search(endpoint_pattern, raw_content)
            if endpoint_match:
                endpoint = endpoint_match.group(1)
            
            # Try to extract status code
            status_code = None
            status_pattern = r'\b([1-5]\d{2})\b'
            for match in re.finditer(status_pattern, raw_content):
                code = int(match.group(1))
                if 100 <= code <= 599:
                    status_code = code
                    break
            
            # Try to extract response time
            response_time = None
            rt_pattern = r'(?:response[_\s]time|duration|took)[\s:]*(\d+\.?\d*)'
            rt_match = re.search(rt_pattern, raw_content, re.IGNORECASE)
            if rt_match:
                try:
                    response_time = float(rt_match.group(1))
                except ValueError:
                    pass
            
            # Try to extract error message
            error_message = None
            if level == "ERROR" or level == "CRITICAL":
                # Look for common error indicators
                error_pattern = r'(?:error|exception|failed)[:\s]*([^,\n]+)'
                error_match = re.search(error_pattern, raw_content, re.IGNORECASE)
                if error_match:
                    error_message = error_match.group(1).strip()
            
            return LogEntry(
                timestamp=timestamp,
                service=self.service_name,
                level=level,
                message=raw_content[:200],  # Truncate for message
                raw_content=raw_content,
                ip_address=ip_address,
                endpoint=endpoint,
                status_code=status_code,
                response_time=response_time,
                error_message=error_message,
            )
        
        except Exception:
            # Last resort: create a basic entry
            return LogEntry(
                timestamp=datetime.now(),
                service=self.service_name,
                level="INFO",
                message=raw_content[:200],
                raw_content=raw_content,
            )
