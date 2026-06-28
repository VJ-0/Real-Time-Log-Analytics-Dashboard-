"""Base collector class."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class RawLogEntry:
    """Represents a raw log entry from a collector."""

    source: str  # Container name or file path
    raw_content: str
    timestamp: datetime
    log_type: str  # "json", "apache", "nginx", "generic"


class BaseCollector(ABC):
    """Abstract base class for log collectors."""

    def __init__(self, name: str):
        """Initialize collector.
        
        Args:
            name: Collector name/identifier
        """
        self.name = name
        self._is_running = False

    @abstractmethod
    def collect(self) -> list[RawLogEntry]:
        """
        Collect logs from source.
        
        Returns:
            List of raw log entries
        """
        pass

    @abstractmethod
    def start(self) -> None:
        """Start collecting logs."""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop collecting logs."""
        pass

    def is_running(self) -> bool:
        """Check if collector is running."""
        return self._is_running
