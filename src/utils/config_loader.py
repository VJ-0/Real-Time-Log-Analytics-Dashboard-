"""Configuration loader for YAML config files."""
import yaml
from pathlib import Path
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class ConfigLoader:
    """Load and manage configuration from YAML files."""

    _instance = None
    _config: Dict[str, Any] = {}

    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super(ConfigLoader, cls).__new__(cls)
        return cls._instance

    def load(self, config_path: str) -> Dict[str, Any]:
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to the YAML configuration file
            
        Returns:
            Configuration dictionary
        """
        config_file = Path(config_path)
        
        if not config_file.exists():
            logger.warning(f"Config file not found: {config_path}, using defaults")
            self._config = self._get_default_config()
            return self._config
        
        try:
            with open(config_file, "r") as f:
                loaded_config = yaml.safe_load(f) or {}
            # Merge with defaults
            self._config = {**self._get_default_config(), **loaded_config}
            logger.info(f"Configuration loaded from {config_path}")
        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML: {e}")
            self._config = self._get_default_config()
        
        return self._config

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key."""
        keys = key.split(".")
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value if value is not None else default

    @staticmethod
    def _get_default_config() -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "app": {
                "name": "Real-Time Log Analytics Dashboard",
                "version": "1.0.0",
                "debug": False,
            },
            "dashboard": {
                "port": 8501,
                "theme": "dark",
                "refresh_interval": 2.0,
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            },
            "collectors": {
                "docker": {
                    "enabled": True,
                    "containers": [],
                },
                "files": {
                    "enabled": True,
                    "paths": [],
                },
            },
            "alerts": {
                "error_rate_threshold": 0.05,
                "response_time_threshold": 5000,
                "failed_login_threshold": 5,
                "cpu_threshold": 80,
                "memory_threshold": 80,
            },
            "export": {
                "formats": ["csv", "json"],
                "max_records": 100000,
            },
        }
