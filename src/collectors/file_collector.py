"""File-based log collector with watchdog support."""
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from .base import BaseCollector, RawLogEntry

logger = logging.getLogger(__name__)


class FileChangeHandler(FileSystemEventHandler):
    """Handle file system events."""

    def __init__(self, collector: "FileCollector"):
        """Initialize handler."""
        self.collector = collector

    def on_modified(self, event):
        """Handle file modification events."""
        if not event.is_directory:
            file_path = Path(event.src_path)
            if self.collector._is_log_file(file_path):
                self.collector._mark_file_changed(str(file_path))


class FileCollector(BaseCollector):
    """Collect logs from local files."""

    def __init__(self, file_paths: Optional[List[str]] = None):
        """
        Initialize file collector.
        
        Args:
            file_paths: List of file or directory paths to monitor
        """
        super().__init__("FileCollector")
        self.file_paths = file_paths or []
        self._observer: Optional[Observer] = None
        self._file_positions: Dict[str, int] = {}  # Track file read positions
        self._changed_files: set = set()

    def _is_log_file(self, path: Path) -> bool:
        """Check if file is a log file."""
        log_extensions = {".log", ".txt", ".json"}
        return path.suffix.lower() in log_extensions

    def _mark_file_changed(self, file_path: str) -> None:
        """Mark a file as changed."""
        self._changed_files.add(file_path)

    def _get_log_files(self) -> List[Path]:
        """Get all log files from configured paths."""
        log_files = []
        
        for path_str in self.file_paths:
            path = Path(path_str)
            
            if path.is_file():
                if self._is_log_file(path):
                    log_files.append(path)
            elif path.is_dir():
                # Recursively find log files
                for file_path in path.rglob("*"):
                    if file_path.is_file() and self._is_log_file(file_path):
                        log_files.append(file_path)
        
        return log_files

    def start(self) -> None:
        """Start monitoring log files."""
        self._is_running = True
        
        # Set up watchdog observer for directories
        self._observer = Observer()
        
        for path_str in self.file_paths:
            path = Path(path_str)
            if path.is_dir() and path.exists():
                handler = FileChangeHandler(self)
                self._observer.schedule(handler, str(path), recursive=True)
        
        if self._observer:
            self._observer.start()
            logger.info("File collector started")

    def stop(self) -> None:
        """Stop monitoring log files."""
        self._is_running = False
        if self._observer:
            self._observer.stop()
            self._observer.join()
        logger.info("File collector stopped")

    def collect(self) -> List[RawLogEntry]:
        """
        Collect new log entries from files.
        
        Returns:
            List of raw log entries
        """
        if not self._is_running:
            return []
        
        entries = []
        log_files = self._get_log_files()
        
        for file_path in log_files:
            try:
                # Get last read position
                last_position = self._file_positions.get(str(file_path), 0)
                
                with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                    # Seek to last position
                    f.seek(last_position)
                    
                    # Read new lines
                    for line in f:
                        line = line.strip()
                        if line:
                            entries.append(
                                RawLogEntry(
                                    source=file_path.name,
                                    raw_content=line,
                                    timestamp=datetime.now(),
                                    log_type=self._detect_log_type(line),
                                )
                            )
                    
                    # Update file position
                    self._file_positions[str(file_path)] = f.tell()
            
            except Exception as e:
                logger.error(f"Error reading {file_path}: {e}")
        
        self._changed_files.clear()
        return entries

    @staticmethod
    def _detect_log_type(content: str) -> str:
        """Detect log format type."""
        content = content.lower()
        
        if content.startswith("{"):
            return "json"
        elif "http/" in content:
            if "GET " in content or "POST " in content:
                return "apache"
            elif "upstream:" in content:
                return "nginx"
        
        return "generic"
