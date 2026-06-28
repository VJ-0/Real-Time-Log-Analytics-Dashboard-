"""Tests for analytics module."""
import pytest
from datetime import datetime, timedelta
from src.parsers.base import LogEntry
from src.analytics.metrics import MetricsCalculator, LogAnalyzer


class TestMetricsCalculator:
    """Test metrics calculator."""

    def test_empty_metrics(self):
        """Test metrics with no entries."""
        calculator = MetricsCalculator(window_size=300)
        
        metrics = calculator.calculate_all_metrics([])
        
        assert metrics["total_logs"] == 0
        assert metrics["error_rate"] == 0.0
        assert metrics["logs_per_second"] == 0.0

    def test_error_rate_calculation(self):
        """Test error rate calculation."""
        calculator = MetricsCalculator(window_size=300)
        
        entries = [
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="ERROR",
                message="Error",
                raw_content="error",
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="INFO",
                message="Info",
                raw_content="info",
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="INFO",
                message="Info",
                raw_content="info",
            ),
        ]
        
        metrics = calculator.calculate_all_metrics(entries)
        
        assert metrics["total_logs"] == 3
        assert metrics["error_rate"] == pytest.approx(33.33, rel=1)
        assert metrics["error_count"] == 1

    def test_response_time_metrics(self):
        """Test response time metric calculation."""
        calculator = MetricsCalculator(window_size=300)
        
        entries = [
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="INFO",
                message="Request",
                raw_content="request",
                response_time=100.0,
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="INFO",
                message="Request",
                raw_content="request",
                response_time=200.0,
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="INFO",
                message="Request",
                raw_content="request",
                response_time=300.0,
            ),
        ]
        
        metrics = calculator.calculate_all_metrics(entries)
        
        assert metrics["avg_response_time"] == 200.0
        assert metrics["max_response_time"] == 300.0

    def test_service_breakdown(self):
        """Test service breakdown calculation."""
        calculator = MetricsCalculator(window_size=300)
        
        entries = [
            LogEntry(
                timestamp=datetime.now(),
                service="api",
                level="INFO",
                message="Request",
                raw_content="request",
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="auth",
                level="INFO",
                message="Login",
                raw_content="login",
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="api",
                level="INFO",
                message="Request",
                raw_content="request",
            ),
        ]
        
        metrics = calculator.calculate_all_metrics(entries)
        
        assert metrics["unique_services"] == 2
        assert metrics["services"]["api"] == 2
        assert metrics["services"]["auth"] == 1

    def test_top_endpoints(self):
        """Test top endpoints calculation."""
        calculator = MetricsCalculator(window_size=300)
        
        entries = [
            LogEntry(
                timestamp=datetime.now(),
                service="api",
                level="INFO",
                message="Request",
                raw_content="request",
                endpoint="/users",
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="api",
                level="INFO",
                message="Request",
                raw_content="request",
                endpoint="/products",
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="api",
                level="INFO",
                message="Request",
                raw_content="request",
                endpoint="/users",
            ),
        ]
        
        metrics = calculator.calculate_all_metrics(entries)
        
        assert len(metrics["top_endpoints"]) == 2
        assert metrics["top_endpoints"][0][0] == "/users"
        assert metrics["top_endpoints"][0][1] == 2


class TestLogAnalyzer:
    """Test log analyzer."""

    def test_analysis(self):
        """Test log analysis."""
        analyzer = LogAnalyzer()
        
        entries = [
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="INFO",
                message="Request",
                raw_content="request",
                response_time=100.0,
            ),
            LogEntry(
                timestamp=datetime.now(),
                service="test",
                level="ERROR",
                message="Error",
                raw_content="error",
            ),
        ]
        
        analysis = analyzer.analyze(entries)
        
        assert "metrics" in analysis
        assert "summary" in analysis
        assert "alerts" in analysis
        assert analysis["metrics"]["total_logs"] == 2

    def test_alert_generation(self):
        """Test alert generation."""
        analyzer = LogAnalyzer()
        
        entries = []
        for _ in range(100):
            entries.append(
                LogEntry(
                    timestamp=datetime.now(),
                    service="test",
                    level="ERROR",
                    message="Error",
                    raw_content="error",
                )
            )
        
        analysis = analyzer.analyze(entries)
        
        # All errors should generate an alert
        assert len(analysis["alerts"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
