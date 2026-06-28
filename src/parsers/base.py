"""Base parser classes."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass
class LogEntry:
    """Represents a parsed log entry."""

    timestamp: datetime
    service: str
    level: str  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    message: str
    raw_content: str
    
    # Optional fields
    ip_address: Optional[str] = None
    endpoint: Optional[str] = None
    http_method: Optional[str] = None
    status_code: Optional[int] = None
    response_time: Optional[float] = None  # milliseconds
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    error_message: Optional[str] = None
    user_agent: Optional[str] = None
    request_id: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_error(self) -> bool:
        """Check if this is an error log."""
        return self.level in ("ERROR", "CRITICAL")


class BaseParser(ABC):
    """Abstract base class for log parsers."""

    def __init__(self, service_name: str):
        """
        Initialize parser.
        
        Args:
            service_name: Name of the service these logs come from
        """
        self.service_name = service_name

    @abstractmethod
    def parse(self, raw_content: str) -> Optional[LogEntry]:
        """
        Parse a single log entry.
        
        Args:
            raw_content: Raw log content string
            
        Returns:
            Parsed LogEntry or None if parsing failed
        """
        pass

    @abstractmethod
    def can_parse(self, raw_content: str) -> bool:
        """
        Check if parser can handle this log format.
        
        Args:
            raw_content: Raw log content
            
        Returns:
            True if parser can handle this format
        """
        pass

    def infer_severity(self, level_str: str) -> str:
        """
        Infer severity level from string.
        
        Args:
            level_str: Severity level string
            
        Returns:
            Normalized severity level
        """
        level_str = level_str.upper()
        
        if "CRITICAL" in level_str or "FATAL" in level_str:
            return "CRITICAL"
        elif "ERROR" in level_str or "ERR" in level_str or "SEVERE" in level_str:
            return "ERROR"
        elif "WARN" in level_str:
            return "WARNING"
        elif "DEBUG" in level_str:
            return "DEBUG"
        else:
            return "INFO"

    def parse_timestamp(self, timestamp_str: str) -> Optional[datetime]:
        """
        Try to parse timestamp from common formats.
        
        Args:
            timestamp_str: Timestamp string
            
        Returns:
            Parsed datetime or None
        """
        formats = [
            "%Y-%m-%d %H:%M:%S,%f",
            "%Y-%m-%d %H:%M:%S.%f",
            "%Y-%m-%d %H:%M:%S",
            "%d/%b/%Y:%H:%M:%S %z",
            "%Y-%m-%dT%H:%M:%S.%fZ",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(timestamp_str, fmt)
            except ValueError:
                continue
        
        # Return current time if parsing fails
        return datetime.now()
