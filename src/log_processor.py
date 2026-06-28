"""Main log processing engine."""
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from collections import deque

from src.collectors.base import BaseCollector, RawLogEntry
from src.parsers.base import BaseParser, LogEntry
from src.parsers.json_parser import JSONParser
from src.parsers.apache_parser import ApacheParser
from src.parsers.nginx_parser import NginxParser
from src.parsers.generic_parser import GenericParser
from src.analytics.metrics import MetricsCalculator, LogAnalyzer
from src.security.detector import SecurityDetector
from src.alerts.manager import AlertManager
from src.alerts.models import AlertType, AlertLevel

logger = logging.getLogger(__name__)


class LogProcessor:
    """Main log processing engine."""

    def __init__(
        self,
        max_entries: int = 10000,
        retention_minutes: int = 60,
    ):
        """
        Initialize log processor.
        
        Args:
            max_entries: Maximum entries to keep in memory
            retention_minutes: How long to keep entries
        """
        self.max_entries = max_entries
        self.retention_minutes = retention_minutes
        self._entries: deque = deque(maxlen=max_entries)
        self._parsers: List[BaseParser] = []
        self._collectors: List[BaseCollector] = []
        self._security_detector = SecurityDetector()
        self._metrics_calculator = MetricsCalculator()
        self._analyzer = LogAnalyzer()
        self._alert_manager = AlertManager()
        self._setup_parsers()

    def _setup_parsers(self) -> None:
        """Set up log parsers in priority order."""
        # Try JSON first, then structured formats, then generic
        self._parsers = [
            JSONParser("unknown"),
            ApacheParser("unknown"),
            NginxParser("unknown"),
            GenericParser("unknown"),
        ]

    def add_collector(self, collector: BaseCollector) -> None:
        """Add a log collector."""
        self._collectors.append(collector)
        logger.info(f"Added collector: {collector.name}")

    def start_collectors(self) -> None:
        """Start all collectors."""
        for collector in self._collectors:
            collector.start()
        logger.info("All collectors started")

    def stop_collectors(self) -> None:
        """Stop all collectors."""
        for collector in self._collectors:
            collector.stop()
        logger.info("All collectors stopped")

    def process(self) -> Dict:
        """
        Process logs from all collectors.
        
        Returns:
            Processing results
        """
        raw_entries = self._collect_logs()
        parsed_entries = self._parse_logs(raw_entries)
        self._detect_security_threats(parsed_entries)
        self._cleanup_old_entries()
        
        # Calculate metrics
        metrics = self._metrics_calculator.calculate_all_metrics(
            list(self._entries)
        )
        
        # Check thresholds and create alerts
        self._check_alert_thresholds(metrics)
        
        return {
            "raw_entries": len(raw_entries),
            "parsed_entries": len(parsed_entries),
            "total_stored": len(self._entries),
            "metrics": metrics,
            "alerts": self._alert_manager.get_alert_summary(),
        }

    def _collect_logs(self) -> List[RawLogEntry]:
        """Collect logs from all collectors."""
        entries = []
        for collector in self._collectors:
            try:
                entries.extend(collector.collect())
            except Exception as e:
                logger.error(f"Error collecting from {collector.name}: {e}")
        return entries

    def _parse_logs(self, raw_entries: List[RawLogEntry]) -> List[LogEntry]:
        """Parse raw log entries."""
        parsed = []
        
        for raw_entry in raw_entries:
            try:
                log_entry = self._parse_single_entry(raw_entry)
                if log_entry:
                    self._entries.append(log_entry)
                    parsed.append(log_entry)
            except Exception as e:
                logger.debug(f"Error parsing log: {e}")
        
        return parsed

    def _parse_single_entry(self, raw_entry: RawLogEntry) -> Optional[LogEntry]:
        """Parse a single raw log entry."""
        # Try parsers in order
        for parser in self._parsers:
            # Update parser service name
            parser.service_name = raw_entry.source
            
            if parser.can_parse(raw_entry.raw_content):
                result = parser.parse(raw_entry.raw_content)
                if result:
                    return result
        
        # Fallback: create minimal entry
        return LogEntry(
            timestamp=raw_entry.timestamp,
            service=raw_entry.source,
            level="INFO",
            message=raw_entry.raw_content[:200],
            raw_content=raw_entry.raw_content,
        )

    def _detect_security_threats(self, entries: List[LogEntry]) -> None:
        """Detect security threats in parsed entries."""
        for entry in entries:
            threats = self._security_detector.detect_threats(entry)
            
            for threat in threats:
                self._alert_manager.create_alert(
                    AlertType.SECURITY_THREAT,
                    AlertLevel.CRITICAL if threat.severity.value == "critical" else AlertLevel.ERROR,
                    f"Security Threat: {threat.threat_type.value}",
                    threat.description,
                    source=entry.ip_address or "unknown",
                    metadata={"threat_type": threat.threat_type.value},
                )

    def _cleanup_old_entries(self) -> None:
        """Remove entries older than retention period."""
        cutoff = datetime.now() - timedelta(minutes=self.retention_minutes)
        
        while self._entries and self._entries[0].timestamp < cutoff:
            self._entries.popleft()

    def _check_alert_thresholds(self, metrics: Dict) -> None:
        """Check metrics and create alerts if thresholds exceeded."""
        error_rate = metrics["error_rate"] / 100  # Convert percentage to decimal
        avg_response_time = metrics["avg_response_time"]
        
        self._alert_manager.check_and_create_alerts(
            error_rate=error_rate,
            error_rate_threshold=0.05,  # 5%
            avg_response_time=avg_response_time,
            response_time_threshold=5000,  # 5000ms
        )

    def get_entries(
        self,
        service: Optional[str] = None,
        level: Optional[str] = None,
        limit: int = 100,
    ) -> List[LogEntry]:
        """
        Get log entries with optional filters.
        
        Args:
            service: Filter by service
            level: Filter by log level
            limit: Maximum entries to return
            
        Returns:
            List of log entries
        """
        filtered = list(self._entries)
        
        if service:
            filtered = [e for e in filtered if e.service == service]
        
        if level:
            filtered = [e for e in filtered if e.level == level]
        
        # Return most recent entries
        return sorted(
            filtered, key=lambda e: e.timestamp, reverse=True
        )[:limit]

    def get_analytics(self) -> Dict:
        """Get comprehensive analytics."""
        return self._analyzer.analyze(list(self._entries))

    def get_security_events(self) -> Dict:
        """Get security-related events."""
        security_alerts = self._alert_manager.get_alerts_by_type(
            AlertType.SECURITY_THREAT
        )
        
        return {
            "total_threats": len(security_alerts),
            "active_threats": len(
                [a for a in security_alerts if not a.resolved]
            ),
            "recent_threats": security_alerts[-10:],
        }

    def export_logs(
        self,
        format: str = "json",
        service: Optional[str] = None,
        level: Optional[str] = None,
    ) -> str:
        """
        Export logs in specified format.
        
        Args:
            format: Export format (json or csv)
            service: Filter by service
            level: Filter by level
            
        Returns:
            Exported data as string
        """
        entries = self.get_entries(service=service, level=level, limit=self.max_entries)
        
        if format == "json":
            import json
            return json.dumps(
                [
                    {
                        "timestamp": e.timestamp.isoformat(),
                        "service": e.service,
                        "level": e.level,
                        "message": e.message,
                        "ip_address": e.ip_address,
                        "endpoint": e.endpoint,
                        "status_code": e.status_code,
                        "response_time": e.response_time,
                    }
                    for e in entries
                ],
                indent=2,
            )
        
        elif format == "csv":
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.DictWriter(
                output,
                fieldnames=[
                    "timestamp",
                    "service",
                    "level",
                    "message",
                    "ip_address",
                    "endpoint",
                    "status_code",
                    "response_time",
                ],
            )
            writer.writeheader()
            
            for e in entries:
                writer.writerow({
                    "timestamp": e.timestamp.isoformat(),
                    "service": e.service,
                    "level": e.level,
                    "message": e.message,
                    "ip_address": e.ip_address,
                    "endpoint": e.endpoint,
                    "status_code": e.status_code,
                    "response_time": e.response_time,
                })
            
            return output.getvalue()
        
        return ""
