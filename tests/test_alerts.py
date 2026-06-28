"""Tests for alert system."""
import pytest
from datetime import datetime, timedelta
from src.alerts.manager import AlertManager
from src.alerts.models import Alert, AlertLevel, AlertType


class TestAlertManager:
    """Test alert manager."""

    def test_create_alert(self):
        """Test creating an alert."""
        manager = AlertManager()
        
        alert = manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.WARNING,
            title="High Error Rate",
            message="Error rate exceeded 5%",
        )
        
        assert alert is not None
        assert alert.title == "High Error Rate"
        assert not alert.resolved

    def test_get_active_alerts(self):
        """Test retrieving active alerts."""
        manager = AlertManager()
        
        manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.WARNING,
            title="Alert 1",
            message="Message 1",
        )
        
        manager.create_alert(
            alert_type=AlertType.RESPONSE_TIME,
            level=AlertLevel.ERROR,
            title="Alert 2",
            message="Message 2",
        )
        
        active = manager.get_active_alerts()
        
        assert len(active) == 2

    def test_resolve_alert(self):
        """Test resolving an alert."""
        manager = AlertManager()
        
        alert = manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.WARNING,
            title="Test Alert",
            message="Test message",
        )
        
        manager.resolve_alert(alert)
        
        assert alert.resolved is True
        assert alert.resolved_at is not None

    def test_get_alerts_by_level(self):
        """Test filtering alerts by level."""
        manager = AlertManager()
        
        manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.CRITICAL,
            title="Critical",
            message="Critical alert",
        )
        
        manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.WARNING,
            title="Warning",
            message="Warning alert",
        )
        
        critical_alerts = manager.get_alerts_by_level(AlertLevel.CRITICAL)
        
        assert len(critical_alerts) == 1
        assert critical_alerts[0].level == AlertLevel.CRITICAL

    def test_get_alerts_by_type(self):
        """Test filtering alerts by type."""
        manager = AlertManager()
        
        manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.WARNING,
            title="Error Rate",
            message="Error rate alert",
        )
        
        manager.create_alert(
            alert_type=AlertType.RESPONSE_TIME,
            level=AlertLevel.WARNING,
            title="Response Time",
            message="Response time alert",
        )
        
        error_rate_alerts = manager.get_alerts_by_type(AlertType.ERROR_RATE)
        
        assert len(error_rate_alerts) == 1
        assert error_rate_alerts[0].alert_type == AlertType.ERROR_RATE

    def test_alert_summary(self):
        """Test alert summary."""
        manager = AlertManager()
        
        manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.CRITICAL,
            title="Critical Alert",
            message="Message",
        )
        
        manager.create_alert(
            alert_type=AlertType.RESPONSE_TIME,
            level=AlertLevel.WARNING,
            title="Warning Alert",
            message="Message",
        )
        
        summary = manager.get_alert_summary()
        
        assert summary["total_active"] == 2
        assert summary["by_level"]["critical"] == 1
        assert summary["by_level"]["warning"] == 1

    def test_check_and_create_alerts_error_rate(self):
        """Test automatic alert creation for high error rate."""
        manager = AlertManager()
        
        alerts = manager.check_and_create_alerts(error_rate=0.10)  # 10% error rate
        
        assert len(alerts) > 0
        assert any(a.alert_type == AlertType.ERROR_RATE for a in alerts)

    def test_check_and_create_alerts_response_time(self):
        """Test automatic alert creation for high response time."""
        manager = AlertManager()
        
        alerts = manager.check_and_create_alerts(
            error_rate=0.01,
            avg_response_time=6000.0,  # 6 seconds
        )
        
        assert len(alerts) > 0
        assert any(a.alert_type == AlertType.RESPONSE_TIME for a in alerts)

    def test_cleanup_old_alerts(self):
        """Test cleanup of old resolved alerts."""
        manager = AlertManager(retention_hours=1)
        
        alert = manager.create_alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.WARNING,
            title="Old Alert",
            message="Old message",
        )
        
        # Resolve and backdate
        alert.resolve()
        alert.resolved_at = datetime.now() - timedelta(hours=2)
        
        removed = manager.cleanup_old_alerts()
        
        assert removed > 0


class TestAlertModel:
    """Test Alert model."""

    def test_alert_resolve(self):
        """Test alert resolution."""
        alert = Alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.WARNING,
            title="Test",
            message="Test message",
            timestamp=datetime.now(),
        )
        
        assert not alert.resolved
        
        alert.resolve()
        
        assert alert.resolved
        assert alert.resolved_at is not None

    def test_alert_repr(self):
        """Test alert string representation."""
        alert = Alert(
            alert_type=AlertType.ERROR_RATE,
            level=AlertLevel.CRITICAL,
            title="Test Alert",
            message="Test message",
            timestamp=datetime.now(),
        )
        
        repr_str = repr(alert)
        
        assert "critical" in repr_str
        assert "Test Alert" in repr_str


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
