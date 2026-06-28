"""JSON log parser."""
import json
import re
from datetime import datetime
from typing import Optional
from .base import BaseParser, LogEntry


class JSONParser(BaseParser):
    """Parse JSON-formatted logs."""

    def can_parse(self, raw_content: str) -> bool:
        """Check if content is valid JSON."""
        try:
            json.loads(raw_content)
            return True
        except (json.JSONDecodeError, ValueError):
            return False

    def parse(self, raw_content: str) -> Optional[LogEntry]:
        """
        Parse JSON log entry.
        
        Args:
            raw_content: JSON log string
            
        Returns:
            Parsed LogEntry or None
        """
        try:
            data = json.loads(raw_content)
            
            # Extract timestamp
            timestamp = datetime.now()
            for ts_key in ["timestamp", "time", "ts", "@timestamp", "datetime"]:
                if ts_key in data:
                    timestamp = self.parse_timestamp(str(data[ts_key]))
                    break
            
            # Extract log level
            level = "INFO"
            for level_key in ["level", "severity", "log_level", "levelname"]:
                if level_key in data:
                    level = self.infer_severity(str(data[level_key]))
                    break
            
            # Extract message
            message = ""
            for msg_key in ["message", "msg", "text", "log", "body"]:
                if msg_key in data:
                    message = str(data[msg_key])
                    break
            
            if not message:
                message = json.dumps(data)
            
            # Extract optional fields
            ip_address = data.get("ip") or data.get("ip_address") or data.get("remote_addr")
            endpoint = data.get("endpoint") or data.get("uri") or data.get("path")
            http_method = data.get("method") or data.get("http_method")
            status_code = data.get("status_code") or data.get("status")
            response_time = data.get("response_time") or data.get("duration")
            user_id = data.get("user_id") or data.get("user")
            session_id = data.get("session_id") or data.get("session")
            error_message = data.get("error") or data.get("error_message")
            user_agent = data.get("user_agent")
            request_id = data.get("request_id") or data.get("trace_id")
            
            # Convert types
            if status_code:
                try:
                    status_code = int(status_code)
                except (ValueError, TypeError):
                    status_code = None
            
            if response_time:
                try:
                    response_time = float(response_time)
                except (ValueError, TypeError):
                    response_time = None
            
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
                session_id=session_id,
                error_message=error_message,
                user_agent=user_agent,
                request_id=request_id,
                metadata=data,
            )
        
        except Exception as e:
            return None
