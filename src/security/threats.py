"""Threat types and classifications."""
from enum import Enum


class ThreatType(Enum):
    """Types of security threats to detect."""

    SQL_INJECTION = "sql_injection"
    XSS = "cross_site_scripting"
    DIRECTORY_TRAVERSAL = "directory_traversal"
    BRUTE_FORCE = "brute_force"
    SUSPICIOUS_IP = "suspicious_ip"
    MALFORMED_REQUEST = "malformed_request"
    COMMAND_INJECTION = "command_injection"
    PATH_TRAVERSAL = "path_traversal"
    XXE = "xml_external_entity"
    INVALID_AUTH = "invalid_authentication"


class ThreatSeverity(Enum):
    """Severity levels for threats."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
