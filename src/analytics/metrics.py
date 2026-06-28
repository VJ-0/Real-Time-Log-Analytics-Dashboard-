"""Metrics calculation module."""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import statistics

from src.parsers.base import LogEntry


class MetricsCalculator:
    """Calculate metrics from log entries."""

    def __init__(self, window_size: int = 300):  # 5 minutes default
        """
        Initialize calculator.
        
        Args:
            window_size: Time window in seconds for metrics calculation
        """
        self.window_size = window_size

    def calculate_all_metrics(
        self, entries: List[LogEntry], current_time: Optional[datetime] = None
    ) -> Dict:
        """
        Calculate comprehensive metrics from log entries.
        
        Args:
            entries: List of log entries
            current_time: Reference time (defaults to now)
            
        Returns:
            Dictionary of calculated metrics
        """
        if current_time is None:
            current_time = datetime.now()

        # Filter entries within time window
        cutoff = current_time - timedelta(seconds=self.window_size)
        recent_entries = [e for e in entries if e.timestamp > cutoff]

        if not recent_entries:
            return self._empty_metrics()

        return {
            "total_logs": len(recent_entries),
            "logs_per_second": self._calculate_logs_per_second(
                recent_entries, self.window_size
            ),
            "error_count": sum(1 for e in recent_entries if e.is_error),
            "error_rate": self._calculate_error_rate(recent_entries),
            "warning_count": sum(
                1 for e in recent_entries if e.level == "WARNING"
            ),
            "info_count": sum(1 for e in recent_entries if e.level == "INFO"),
            "debug_count": sum(1 for e in recent_entries if e.level == "DEBUG"),
            "critical_count": sum(
                1 for e in recent_entries if e.level == "CRITICAL"
            ),
            "unique_services": len(set(e.service for e in recent_entries)),
            "services": self._get_service_breakdown(recent_entries),
            "status_codes": self._get_status_code_breakdown(recent_entries),
            "avg_response_time": self._calculate_avg_response_time(recent_entries),
            "p95_response_time": self._calculate_percentile_response_time(recent_entries, 95),
            "p99_response_time": self._calculate_percentile_response_time(recent_entries, 99),
            "max_response_time": self._calculate_max_response_time(recent_entries),
            "top_endpoints": self._get_top_endpoints(recent_entries),
            "top_errors": self._get_top_errors(recent_entries),
            "top_ips": self._get_top_ips(recent_entries),
            "unique_users": len(
                set(e.user_id for e in recent_entries if e.user_id)
            ),
            "unique_ips": len(set(e.ip_address for e in recent_entries if e.ip_address)),
        }

    def _filter_by_time_window(
        self, entries: List[LogEntry], current_time: datetime
    ) -> List[LogEntry]:
        """Filter entries within time window."""
        cutoff = current_time - timedelta(seconds=self.window_size)
        return [e for e in entries if e.timestamp > cutoff]

    @staticmethod
    def _calculate_logs_per_second(entries: List[LogEntry], window_size: int) -> float:
        """Calculate logs per second."""
        if window_size <= 0:
            return 0.0
        return len(entries) / window_size

    @staticmethod
    def _calculate_error_rate(entries: List[LogEntry]) -> float:
        """Calculate error rate as percentage."""
        if not entries:
            return 0.0
        error_count = sum(1 for e in entries if e.is_error)
        return (error_count / len(entries)) * 100

    @staticmethod
    def _calculate_avg_response_time(entries: List[LogEntry]) -> Optional[float]:
        """Calculate average response time in milliseconds."""
        response_times = [
            e.response_time for e in entries
            if e.response_time is not None and e.response_time > 0
        ]
        if not response_times:
            return None
        return statistics.mean(response_times)

    @staticmethod
    def _calculate_percentile_response_time(
        entries: List[LogEntry], percentile: int
    ) -> Optional[float]:
        """Calculate percentile response time."""
        response_times = sorted(
            [
                e.response_time for e in entries
                if e.response_time is not None and e.response_time > 0
            ]
        )
        if not response_times:
            return None
        index = int(len(response_times) * percentile / 100)
        return response_times[min(index, len(response_times) - 1)]

    @staticmethod
    def _calculate_max_response_time(entries: List[LogEntry]) -> Optional[float]:
        """Calculate maximum response time."""
        response_times = [
            e.response_time for e in entries
            if e.response_time is not None
        ]
        return max(response_times) if response_times else None

    @staticmethod
    def _get_service_breakdown(entries: List[LogEntry]) -> Dict[str, int]:
        """Get log count by service."""
        breakdown = {}
        for entry in entries:
            breakdown[entry.service] = breakdown.get(entry.service, 0) + 1
        return breakdown

    @staticmethod
    def _get_status_code_breakdown(entries: List[LogEntry]) -> Dict[str, int]:
        """Get log count by status code."""
        breakdown = {}
        for entry in entries:
            if entry.status_code:
                code = str(entry.status_code)
                breakdown[code] = breakdown.get(code, 0) + 1
        return breakdown

    @staticmethod
    def _get_top_endpoints(entries: List[LogEntry], limit: int = 10) -> List[tuple]:
        """Get top endpoints by request count."""
        endpoint_counts = {}
        for entry in entries:
            if entry.endpoint:
                endpoint_counts[entry.endpoint] = (
                    endpoint_counts.get(entry.endpoint, 0) + 1
                )
        return sorted(endpoint_counts.items(), key=lambda x: x[1], reverse=True)[
            :limit
        ]

    @staticmethod
    def _get_top_errors(entries: List[LogEntry], limit: int = 10) -> List[tuple]:
        """Get top error messages."""
        error_messages = {}
        for entry in entries:
            if entry.is_error and entry.error_message:
                msg = entry.error_message[:100]
                error_messages[msg] = error_messages.get(msg, 0) + 1
        return sorted(
            error_messages.items(), key=lambda x: x[1], reverse=True
        )[:limit]

    @staticmethod
    def _get_top_ips(entries: List[LogEntry], limit: int = 10) -> List[tuple]:
        """Get top IP addresses by request count."""
        ip_counts = {}
        for entry in entries:
            if entry.ip_address:
                ip_counts[entry.ip_address] = ip_counts.get(entry.ip_address, 0) + 1
        return sorted(ip_counts.items(), key=lambda x: x[1], reverse=True)[:limit]

    @staticmethod
    def _empty_metrics() -> Dict:
        """Return empty metrics dictionary."""
        return {
            "total_logs": 0,
            "logs_per_second": 0.0,
            "error_count": 0,
            "error_rate": 0.0,
            "warning_count": 0,
            "info_count": 0,
            "debug_count": 0,
            "critical_count": 0,
            "unique_services": 0,
            "services": {},
            "status_codes": {},
            "avg_response_time": None,
            "p95_response_time": None,
            "p99_response_time": None,
            "max_response_time": None,
            "top_endpoints": [],
            "top_errors": [],
            "top_ips": [],
            "unique_users": 0,
            "unique_ips": 0,
        }


class LogAnalyzer:
    """Analyze logs and provide insights."""

    def __init__(self):
        """Initialize analyzer."""
        self.metrics_calculator = MetricsCalculator()

    def analyze(self, entries: List[LogEntry]) -> Dict:
        """
        Analyze log entries comprehensively.
        
        Args:
            entries: List of log entries
            
        Returns:
            Analysis results
        """
        metrics = self.metrics_calculator.calculate_all_metrics(entries)
        
        return {
            "metrics": metrics,
            "summary": self._generate_summary(metrics),
            "alerts": self._generate_alerts(metrics),
        }

    @staticmethod
    def _generate_summary(metrics: Dict) -> Dict:
        """Generate summary from metrics."""
        return {
            "total_logs": metrics["total_logs"],
            "error_percentage": f"{metrics['error_rate']:.2f}%",
            "avg_response_time": (
                f"{metrics['avg_response_time']:.2f}ms"
                if metrics["avg_response_time"] else "N/A"
            ),
            "p95_response_time": (
                f"{metrics['p95_response_time']:.2f}ms"
                if metrics["p95_response_time"] else "N/A"
            ),
        }

    @staticmethod
    def _generate_alerts(metrics: Dict) -> List[str]:
        """Generate alerts based on metrics."""
        alerts = []
        
        if metrics["error_rate"] > 5:
            alerts.append(f"High error rate: {metrics['error_rate']:.2f}%")
        
        if metrics["avg_response_time"] and metrics["avg_response_time"] > 5000:
            alerts.append(
                f"High average response time: {metrics['avg_response_time']:.2f}ms"
            )
        
        if metrics["critical_count"] > 0:
            alerts.append(f"Critical errors detected: {metrics['critical_count']}")
        
        return alerts
