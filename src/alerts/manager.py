"""Alert management system."""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import deque
import logging

from .models import Alert, AlertLevel, AlertType

logger = logging.getLogger(__name__)


class AlertManager:
    """Manage application alerts."""

    def __init__(self, max_alerts: int = 1000, retention_hours: int = 24):
        """
        Initialize alert manager.
        
        Args:
            max_alerts: Maximum alerts to store in memory
            retention_hours: How long to keep resolved alerts
        """
        self.max_alerts = max_alerts
        self.retention_hours = retention_hours
        self._alerts: deque = deque(maxlen=max_alerts)
        self._active_alerts: Dict[str, Alert] = {}

    def create_alert(
        self,
        alert_type: AlertType,
        level: AlertLevel,
        title: str,
        message: str,
        source: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> Alert:
        """
        Create and store a new alert.
        
        Args:
            alert_type: Type of alert
            level: Alert severity level
            title: Alert title
            message: Alert message
            source: Alert source (optional)
            metadata: Additional data (optional)
            
        Returns:
            Created alert
        """
        alert = Alert(
            alert_type=alert_type,
            level=level,
            title=title,
            message=message,
            timestamp=datetime.now(),
            source=source,
            metadata=metadata or {},
        )

        self._alerts.append(alert)
        
        # Track active alerts
        alert_key = f"{alert_type.value}_{source}"
        self._active_alerts[alert_key] = alert

        logger.info(f"Alert created: {alert}")
        return alert

    def resolve_alert(self, alert: Alert) -> None:
        """
        Resolve an alert.
        
        Args:
            alert: Alert to resolve
        """
        alert.resolve()
        alert_key = f"{alert.alert_type.value}_{alert.source}"
        if alert_key in self._active_alerts:
            del self._active_alerts[alert_key]
        logger.info(f"Alert resolved: {alert}")

    def get_active_alerts(self) -> List[Alert]:
        """Get all active (unresolved) alerts."""
        return [a for a in self._active_alerts.values() if not a.resolved]

    def get_recent_alerts(self, limit: int = 50) -> List[Alert]:
        """Get recent alerts."""
        return list(self._alerts)[-limit:]

    def get_alerts_by_level(self, level: AlertLevel) -> List[Alert]:
        """Get all alerts of a specific level."""
        return [a for a in self._alerts if a.level == level]

    def get_alerts_by_type(self, alert_type: AlertType) -> List[Alert]:
        """Get all alerts of a specific type."""
        return [a for a in self._alerts if a.alert_type == alert_type]

    def get_alerts_by_source(self, source: str) -> List[Alert]:
        """Get all alerts from a specific source."""
        return [a for a in self._alerts if a.source == source]

    def cleanup_old_alerts(self) -> int:
        """
        Remove resolved alerts older than retention period.
        
        Returns:
            Number of alerts removed
        """
        cutoff = datetime.now() - timedelta(hours=self.retention_hours)
        
        # Count alerts to remove
        removed = 0
        temp_alerts = deque()
        
        for alert in self._alerts:
            if alert.resolved and alert.resolved_at and alert.resolved_at < cutoff:
                removed += 1
            else:
                temp_alerts.append(alert)
        
        self._alerts = temp_alerts
        return removed

    def get_alert_summary(self) -> Dict:
        """Get summary of current alerts."""
        active = self.get_active_alerts()
        
        return {
            "total_active": len(active),
            "by_level": {
                "critical": len([a for a in active if a.level == AlertLevel.CRITICAL]),
                "error": len([a for a in active if a.level == AlertLevel.ERROR]),
                "warning": len([a for a in active if a.level == AlertLevel.WARNING]),
                "info": len([a for a in active if a.level == AlertLevel.INFO]),
            },
            "recent": self.get_recent_alerts(10),
        }

    def check_and_create_alerts(
        self,
        error_rate: float,
        error_rate_threshold: float = 0.05,
        avg_response_time: Optional[float] = None,
        response_time_threshold: float = 5000,
    ) -> List[Alert]:
        """
        Check metrics and create alerts if thresholds exceeded.
        
        Args:
            error_rate: Current error rate (0.0-1.0)
            error_rate_threshold: Threshold for error rate
            avg_response_time: Current average response time in ms
            response_time_threshold: Threshold for response time
            
        Returns:
            List of created alerts
        """
        alerts = []

        # Check error rate
        if error_rate > error_rate_threshold:
            alert = self.create_alert(
                AlertType.ERROR_RATE,
                AlertLevel.ERROR if error_rate > error_rate_threshold * 2 else AlertLevel.WARNING,
                "High Error Rate",
                f"Error rate is {error_rate*100:.2f}%, threshold is {error_rate_threshold*100:.2f}%",
                metadata={"error_rate": error_rate, "threshold": error_rate_threshold},
            )
            alerts.append(alert)

        # Check response time
        if avg_response_time and avg_response_time > response_time_threshold:
            alert = self.create_alert(
                AlertType.RESPONSE_TIME,
                AlertLevel.WARNING,
                "High Response Time",
                f"Average response time is {avg_response_time:.2f}ms, threshold is {response_time_threshold}ms",
                metadata={
                    "avg_response_time": avg_response_time,
                    "threshold": response_time_threshold,
                },
            )
            alerts.append(alert)

        return alerts
