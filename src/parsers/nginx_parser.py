"""Nginx log format parser."""
import re
from datetime import datetime
from typing import Optional
from .base import BaseParser, LogEntry


class NginxParser(BaseParser):
    """Parse Nginx log format logs."""

    # Nginx log format regex
    # 127.0.0.1 - - [01/Jan/2021:12:00:00 +0000] "GET /path HTTP/1.1" 200 1024 "-" "user-agent" 0.123
    PATTERN = re.compile(
        r'(?P<ip>[\d.]+) - (?P<user>[\w.-]*) \[(?P<timestamp>[^\]]+)\] '
        r'"(?P<method>\w+) (?P<endpoint>[^ ]+) HTTP/(?P<http_version>[\d.]+)" '
        r'(?P<status>\d+) (?P<size>\d+|-) '
        r'"(?P<referer>[^"]*)" "(?P<user_agent>[^"]*)"'
        r'(?:\s+(?P<response_time>[\d.]+))?'
    )

    def can_parse(self, raw_content: str) -> bool:
        """Check if content matches Nginx log format."""
        return bool(self.PATTERN.match(raw_content))

    def parse(self, raw_content: str) -> Optional[LogEntry]:
        """
        Parse Nginx log entry.
        
        Args:
            raw_content: Nginx log line
            
        Returns:
            Parsed LogEntry or None
        """
        match = self.PATTERN.match(raw_content)
        if not match:
            return None
        
        try:
            groups = match.groupdict()
            
            ip_address = groups.get("ip")
            endpoint = groups.get("endpoint")
            http_method = groups.get("method")
            status_code = int(groups.get("status", 0))
            user_agent = groups.get("user_agent")
            user_id = groups.get("user") or None
            
            # Parse timestamp
            timestamp = self.parse_timestamp(groups.get("timestamp", ""))
            
            # Infer severity from status code
            if status_code >= 500:
                level = "ERROR"
            elif status_code >= 400:
                level = "WARNING"
            else:
                level = "INFO"
            
            # Extract response time (in seconds, convert to ms)
            response_time = None
            rt_str = groups.get("response_time")
            if rt_str:
                try:
                    response_time = float(rt_str) * 1000  # Convert to milliseconds
                except ValueError:
                    pass
            
            # Extract response size
            size = groups.get("size")
            if size == "-":
                size = 0
            else:
                try:
                    size = int(size)
                except ValueError:
                    size = 0
            
            message = f"{http_method} {endpoint} -> {status_code} ({size} bytes)"
            
            return LogEntry(
                timestamp=timestamp,
                service=self.service_name,
                level=level,
                message=message,
                raw_content=raw_content,
                ip_address=ip_address,
                endpoint=endpoint,
                http_method=http_method,
                status_code=status_code,
                response_time=response_time,
                user_id=user_id,
                user_agent=user_agent,
            )
        
        except Exception as e:
            return None
