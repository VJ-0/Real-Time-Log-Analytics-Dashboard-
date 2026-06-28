"""Log collectors module."""
from .base import BaseCollector
from .docker_collector import DockerCollector
from .file_collector import FileCollector

__all__ = ["BaseCollector", "DockerCollector", "FileCollector"]
