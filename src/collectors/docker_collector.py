"""Docker container log collector."""
import logging
from datetime import datetime
from typing import Optional, List
import docker
from docker.errors import DockerException
from .base import BaseCollector, RawLogEntry

logger = logging.getLogger(__name__)


class DockerCollector(BaseCollector):
    """Collect logs from Docker containers."""

    def __init__(self, container_names: Optional[List[str]] = None):
        """
        Initialize Docker collector.
        
        Args:
            container_names: List of container names to monitor. If None, monitors all.
        """
        super().__init__("DockerCollector")
        self.container_names = container_names or []
        self._client: Optional[docker.DockerClient] = None
        self._containers: dict = {}
        self._last_log_ids: dict = {}
        self._connect()

    def _connect(self) -> bool:
        """Connect to Docker daemon."""
        try:
            self._client = docker.from_env()
            self._client.ping()
            logger.info("Connected to Docker daemon")
            return True
        except DockerException as e:
            logger.warning(f"Could not connect to Docker: {e}")
            self._client = None
            return False

    def _get_containers(self) -> List:
        """Get list of containers to monitor."""
        if not self._client:
            return []
        
        try:
            all_containers = self._client.containers.list()
            
            if self.container_names:
                containers = [
                    c for c in all_containers
                    if c.name in self.container_names or any(
                        name in c.name for name in self.container_names
                    )
                ]
            else:
                containers = all_containers
            
            return containers
        except Exception as e:
            logger.error(f"Error listing containers: {e}")
            return []

    def start(self) -> None:
        """Start collecting Docker logs."""
        self._is_running = True
        if not self._client:
            self._connect()
        logger.info("Docker collector started")

    def stop(self) -> None:
        """Stop collecting Docker logs."""
        self._is_running = False
        if self._client:
            self._client.close()
        logger.info("Docker collector stopped")

    def collect(self) -> List[RawLogEntry]:
        """
        Collect logs from Docker containers.
        
        Returns:
            List of raw log entries
        """
        if not self._is_running or not self._client:
            return []
        
        entries = []
        containers = self._get_containers()
        
        for container in containers:
            try:
                container_id = container.id
                container_name = container.name
                
                # Get logs since last collection
                since = self._last_log_ids.get(container_id, 0)
                
                logs = container.logs(
                    stdout=True,
                    stderr=True,
                    since=since,
                    stream=False,
                )
                
                if isinstance(logs, bytes):
                    logs = logs.decode("utf-8", errors="replace")
                
                # Process each line
                for line in logs.split("\n"):
                    if line.strip():
                        entries.append(
                            RawLogEntry(
                                source=container_name,
                                raw_content=line,
                                timestamp=datetime.now(),
                                log_type="generic",
                            )
                        )
                
                # Update last collection time
                self._last_log_ids[container_id] = int(datetime.now().timestamp())
                
            except Exception as e:
                logger.error(f"Error collecting logs from {container.name}: {e}")
        
        return entries
