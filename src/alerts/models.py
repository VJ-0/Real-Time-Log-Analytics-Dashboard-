"""Alert models and data classes."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any


class AlertLevel(Enum):
    """Alert severity levels."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertType(Enum):
    """Types of alerts."""

    ERROR_RATE = "error_rate"
    RESPONSE_TIME = "response_time"
    FAILED_LOGIN = "failed_login"
    SECURITY_THREAT = "security_threat"
    SERVICE_DOWN = "service_down"
    RESOURCE_USAGE = "resource_usage"
    ANOMALY = "anomaly"
    CUSTOM = "custom"


@dataclass
class Alert:
    """Alert message."""

    alert_type: AlertType
    level: AlertLevel
    title: str
    message: str
    timestamp: datetime
    source: Optional[str] = None  # Service, IP, etc.
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def resolve(self) -> None:
        """Mark alert as resolved."""
        self.resolved = True
        self.resolved_at = datetime.now()

    def __repr__(self) -> str:
        return f"Alert({self.level.value}, {self.title})"
