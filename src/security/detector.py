"""Security threat detector."""
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict
import logging

from src.parsers.base import LogEntry
from .threats import ThreatType, ThreatSeverity

logger = logging.getLogger(__name__)


class SecurityEvent:
    """Represents a detected security event."""

    def __init__(
        self,
        threat_type: ThreatType,
        severity: ThreatSeverity,
        log_entry: LogEntry,
        description: str,
    ):
        """Initialize security event."""
        self.threat_type = threat_type
        self.severity = severity
        self.log_entry = log_entry
        self.description = description
        self.timestamp = log_entry.timestamp

    def __repr__(self) -> str:
        return (
            f"SecurityEvent({self.threat_type.value}, {self.severity.value}, "
            f"{self.log_entry.ip_address})"
        )


class SecurityDetector:
    """Detect security threats in log entries."""

    def __init__(self):
        """Initialize detector."""
        self._ip_request_history: Dict[str, List[datetime]] = defaultdict(list)
        self._failed_logins: Dict[str, List[datetime]] = defaultdict(list)

    def detect_threats(self, log_entry: LogEntry) -> List[SecurityEvent]:
        """
        Detect security threats in a log entry.
        
        Args:
            log_entry: Parsed log entry
            
        Returns:
            List of detected security events
        """
        threats = []

        # SQL Injection detection
        if self._detect_sql_injection(log_entry):
            threats.append(
                SecurityEvent(
                    ThreatType.SQL_INJECTION,
                    ThreatSeverity.CRITICAL,
                    log_entry,
                    "SQL Injection pattern detected in request",
                )
            )

        # XSS detection
        if self._detect_xss(log_entry):
            threats.append(
                SecurityEvent(
                    ThreatType.XSS,
                    ThreatSeverity.CRITICAL,
                    log_entry,
                    "Cross-Site Scripting pattern detected",
                )
            )

        # Directory traversal detection
        if self._detect_directory_traversal(log_entry):
            threats.append(
                SecurityEvent(
                    ThreatType.DIRECTORY_TRAVERSAL,
                    ThreatSeverity.HIGH,
                    log_entry,
                    "Directory traversal attempt detected",
                )
            )

        # Command injection detection
        if self._detect_command_injection(log_entry):
            threats.append(
                SecurityEvent(
                    ThreatType.COMMAND_INJECTION,
                    ThreatSeverity.CRITICAL,
                    log_entry,
                    "Command injection pattern detected",
                )
            )

        # Failed authentication attempts
        if self._detect_failed_auth(log_entry):
            threats.append(
                SecurityEvent(
                    ThreatType.INVALID_AUTH,
                    ThreatSeverity.MEDIUM,
                    log_entry,
                    "Failed authentication attempt",
                )
            )

        # Brute force detection
        if self._detect_brute_force(log_entry):
            threats.append(
                SecurityEvent(
                    ThreatType.BRUTE_FORCE,
                    ThreatSeverity.HIGH,
                    log_entry,
                    "Potential brute force attack detected",
                )
            )

        # Suspicious IP detection
        if self._detect_suspicious_ip(log_entry):
            threats.append(
                SecurityEvent(
                    ThreatType.SUSPICIOUS_IP,
                    ThreatSeverity.MEDIUM,
                    log_entry,
                    "IP address showing suspicious activity",
                )
            )

        return threats

    @staticmethod
    def _detect_sql_injection(log_entry: LogEntry) -> bool:
        """Detect SQL injection patterns."""
        patterns = [
            r"(\bUNION\b.*\bSELECT\b)",
            r"(\bOR\b.*?=.*')",
            r"(';.*?--)",
            r"(\bdrop\b.*\btable\b)",
            r"(\binsert\b.*\binto\b)",
            r"(\bupdate\b.*\bset\b)",
            r"(\bdelete\b.*\bfrom\b)",
        ]

        content = (
            (log_entry.endpoint or "") + (log_entry.message or "") + 
            (log_entry.raw_content or "")
        ).lower()

        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        return False

    @staticmethod
    def _detect_xss(log_entry: LogEntry) -> bool:
        """Detect XSS patterns."""
        patterns = [
            r"(<script[^>]*>)",
            r"(javascript:)",
            r"(on\w+\s*=)",
            r"(<iframe[^>]*>)",
            r"(<object[^>]*>)",
            r"(<embed[^>]*>)",
            r"(eval\()",
        ]

        content = (
            (log_entry.endpoint or "") + (log_entry.message or "") + 
            (log_entry.raw_content or "")
        ).lower()

        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        return False

    @staticmethod
    def _detect_directory_traversal(log_entry: LogEntry) -> bool:
        """Detect directory traversal patterns."""
        patterns = [
            r"(\.\.\/)",
            r"(\.\.[\\])",
            r"(%2e%2e)",
            r"(\.\.\\)",
            r"(\.\.\/\.\.)",
        ]

        endpoint = (log_entry.endpoint or "").lower()

        for pattern in patterns:
            if re.search(pattern, endpoint, re.IGNORECASE):
                return True
        return False

    @staticmethod
    def _detect_command_injection(log_entry: LogEntry) -> bool:
        """Detect command injection patterns."""
        patterns = [
            r"([;&|`$()].*(?:cat|ls|rm|curl|wget|bash|sh))",
            r"(backtick[^`]*`)",
            r"(\$\(.*\))",
            r"(;.*\bwget\b)",
        ]

        content = (
            (log_entry.endpoint or "") + (log_entry.message or "") + 
            (log_entry.raw_content or "")
        ).lower()

        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        return False

    @staticmethod
    def _detect_failed_auth(log_entry: LogEntry) -> bool:
        """Detect failed authentication."""
        # Check for 401 or 403 status codes
        if log_entry.status_code in (401, 403):
            return True
        
        # Check for auth-related error messages
        error_patterns = [
            r"(unauthorized)",
            r"(forbidden)",
            r"(authentication failed)",
            r"(invalid credentials)",
            r"(login failed)",
        ]

        content = (log_entry.message or log_entry.raw_content or "").lower()
        for pattern in error_patterns:
            if re.search(pattern, content):
                return True

        return False

    def _detect_brute_force(self, log_entry: LogEntry) -> bool:
        """Detect brute force attacks."""
        if not log_entry.ip_address:
            return False

        # Check for multiple 401/403 responses from same IP
        ip = log_entry.ip_address
        
        if log_entry.status_code in (401, 403):
            self._failed_logins[ip].append(log_entry.timestamp)
            
            # Clean old entries (older than 5 minutes)
            cutoff = log_entry.timestamp - timedelta(minutes=5)
            self._failed_logins[ip] = [
                ts for ts in self._failed_logins[ip] if ts > cutoff
            ]
            
            # Threshold: 5+ failed attempts in 5 minutes
            if len(self._failed_logins[ip]) >= 5:
                return True

        return False

    def _detect_suspicious_ip(self, log_entry: LogEntry) -> bool:
        """Detect suspicious IP activity."""
        if not log_entry.ip_address:
            return False

        ip = log_entry.ip_address

        # Track requests from IP
        self._ip_request_history[ip].append(log_entry.timestamp)

        # Clean old entries (older than 1 minute)
        cutoff = log_entry.timestamp - timedelta(minutes=1)
        self._ip_request_history[ip] = [
            ts for ts in self._ip_request_history[ip] if ts > cutoff
        ]

        # Threshold: 50+ requests in 1 minute
        if len(self._ip_request_history[ip]) >= 50:
            return True

        # Check for errors from same IP
        error_count = sum(
            1 for ts in self._ip_request_history[ip]
            if ts > (log_entry.timestamp - timedelta(minutes=1))
        )

        if error_count >= 10 and log_entry.is_error:
            return True

        return False
