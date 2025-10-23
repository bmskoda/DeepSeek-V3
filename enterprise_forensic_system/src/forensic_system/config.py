"""
Enterprise Forensic System - Configuration Management
Secure configuration loader with environment variable support
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field
import yaml
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing"""
    pass


@dataclass
class APIConfig:
    """API configuration settings"""
    api_key: str
    base_url: str
    timeout: int = 30
    max_retries: int = 4
    retry_backoff_factor: int = 2
    enabled: bool = True

    def __post_init__(self):
        """Validate configuration after initialization"""
        if not self.api_key or self.api_key.startswith("your_"):
            raise ConfigurationError(
                f"Invalid API key. Please set proper credentials in .env file"
            )


@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    url: str
    pool_size: int = 10
    max_overflow: int = 20
    pool_recycle: int = 3600


@dataclass
class AnalysisConfig:
    """Analysis module configuration"""
    max_cycles: int = 1000
    cycle_sleep_seconds: int = 1
    error_retry_delay: int = 5
    max_concurrent_tasks: int = 10
    enable_continuous_learning: bool = True
    enable_pattern_detection: bool = True


@dataclass
class GraphAnalysisConfig:
    """Graph analysis configuration"""
    max_nodes: int = 1000000
    max_edges: int = 10000000
    max_analysis_depth: int = 10
    enable_hypergraph: bool = True
    enable_tetrahedral_decomposition: bool = True


@dataclass
class MonitoringConfig:
    """Monitoring and metrics configuration"""
    enable_prometheus: bool = True
    enable_grafana: bool = True
    enable_alerting: bool = True
    prometheus_port: int = 9090
    grafana_port: int = 3000


@dataclass
class SecurityConfig:
    """Security configuration"""
    enable_encryption: bool = True
    enable_audit_logging: bool = True
    encryption_key_path: Optional[Path] = None
    key_rotation_days: int = 90


@dataclass
class SystemConfig:
    """Main system configuration"""
    name: str = "Enterprise Forensic Investigation System"
    version: str = "2.0.0"
    log_level: str = "INFO"
    log_file: Path = Path("logs/forensic_system.log")

    # Sub-configurations
    apis: Dict[str, APIConfig] = field(default_factory=dict)
    database: Optional[DatabaseConfig] = None
    analysis: AnalysisConfig = field(default_factory=AnalysisConfig)
    graph_analysis: GraphAnalysisConfig = field(default_factory=GraphAnalysisConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)

    # Paths
    base_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent)
    config_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent / "config")
    data_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent / "data")
    logs_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent.parent / "logs")


class ConfigLoader:
    """Secure configuration loader with environment variable support"""

    def __init__(self, env_file: Optional[Path] = None, config_file: Optional[Path] = None):
        """
        Initialize configuration loader

        Args:
            env_file: Path to .env file (defaults to .env in base directory)
            config_file: Path to config.yaml file (defaults to config/config.yaml)
        """
        self.base_dir = Path(__file__).parent.parent.parent
        self.env_file = env_file or self.base_dir / ".env"
        self.config_file = config_file or self.base_dir / "config" / "config.yaml"

        # Load environment variables
        self._load_environment()

        # Load YAML configuration
        self.yaml_config = self._load_yaml_config()

    def _load_environment(self) -> None:
        """Load environment variables from .env file"""
        if self.env_file.exists():
            load_dotenv(self.env_file)
            logger.info(f"Loaded environment variables from {self.env_file}")
        else:
            logger.warning(
                f"Environment file {self.env_file} not found. "
                f"Please copy .env.example to .env and configure your credentials."
            )

    def _load_yaml_config(self) -> Dict[str, Any]:
        """Load YAML configuration file"""
        if not self.config_file.exists():
            raise ConfigurationError(f"Configuration file {self.config_file} not found")

        with open(self.config_file, 'r') as f:
            config = yaml.safe_load(f)

        logger.info(f"Loaded configuration from {self.config_file}")
        return config

    def _get_env(self, key: str, default: Optional[str] = None, required: bool = False) -> Optional[str]:
        """
        Get environment variable with validation

        Args:
            key: Environment variable name
            default: Default value if not found
            required: If True, raise error if not found

        Returns:
            Environment variable value

        Raises:
            ConfigurationError: If required variable is not found
        """
        value = os.getenv(key, default)

        if required and not value:
            raise ConfigurationError(f"Required environment variable {key} is not set")

        return value

    def load_api_config(self, api_name: str) -> APIConfig:
        """
        Load API configuration for a specific API

        Args:
            api_name: Name of the API (e.g., 'uspto', 'chainalysis')

        Returns:
            APIConfig object
        """
        api_name_upper = api_name.upper()

        # Get from environment variables (highest priority)
        api_key = self._get_env(f"{api_name_upper}_API_KEY")
        base_url = self._get_env(f"{api_name_upper}_BASE_URL")

        # Get from YAML config as fallback
        yaml_api_config = self.yaml_config.get("data_sources", {}).get("apis", {}).get(api_name, {})

        if not base_url:
            base_url = yaml_api_config.get("base_url")

        # Validate we have required values
        if not api_key:
            raise ConfigurationError(
                f"API key for {api_name} not found in environment variables. "
                f"Please set {api_name_upper}_API_KEY in your .env file"
            )

        if not base_url:
            raise ConfigurationError(
                f"Base URL for {api_name} not found. "
                f"Please set {api_name_upper}_BASE_URL in your .env file or config.yaml"
            )

        return APIConfig(
            api_key=api_key,
            base_url=base_url,
            timeout=yaml_api_config.get("timeout", 30),
            max_retries=yaml_api_config.get("max_retries", 4),
            enabled=yaml_api_config.get("enabled", True)
        )

    def load_database_config(self) -> DatabaseConfig:
        """Load database configuration"""
        database_url = self._get_env("DATABASE_URL", required=True)

        return DatabaseConfig(
            url=database_url,
            pool_size=int(self._get_env("DB_POOL_SIZE", "10")),
            max_overflow=int(self._get_env("DB_MAX_OVERFLOW", "20"))
        )

    def load_analysis_config(self) -> AnalysisConfig:
        """Load analysis configuration"""
        analysis_yaml = self.yaml_config.get("analysis", {}).get("parameters", {})

        return AnalysisConfig(
            max_cycles=int(self._get_env("MAX_ANALYSIS_CYCLES", str(analysis_yaml.get("max_cycles", 1000)))),
            cycle_sleep_seconds=int(self._get_env("CYCLE_SLEEP_SECONDS", str(analysis_yaml.get("cycle_sleep_seconds", 1)))),
            error_retry_delay=int(self._get_env("ERROR_RETRY_DELAY", "5")),
            max_concurrent_tasks=int(self._get_env("MAX_CONCURRENT_TASKS", str(analysis_yaml.get("max_concurrent_tasks", 10)))),
            enable_continuous_learning=analysis_yaml.get("enable_continuous_learning", True),
            enable_pattern_detection=analysis_yaml.get("enable_pattern_detection", True)
        )

    def load_graph_analysis_config(self) -> GraphAnalysisConfig:
        """Load graph analysis configuration"""
        graph_yaml = self.yaml_config.get("graph_analysis", {}).get("limits", {})

        return GraphAnalysisConfig(
            max_nodes=graph_yaml.get("max_nodes", 1000000),
            max_edges=graph_yaml.get("max_edges", 10000000),
            max_analysis_depth=graph_yaml.get("max_analysis_depth", 10),
            enable_hypergraph=self._get_env("ENABLE_HYPERGRAPH_ANALYSIS", "true").lower() == "true",
            enable_tetrahedral_decomposition=self._get_env("ENABLE_TETRAHEDRAL_DECOMPOSITION", "true").lower() == "true"
        )

    def load_monitoring_config(self) -> MonitoringConfig:
        """Load monitoring configuration"""
        monitoring_yaml = self.yaml_config.get("monitoring", {})

        return MonitoringConfig(
            enable_prometheus=self._get_env("ENABLE_METRICS", "true").lower() == "true",
            enable_grafana=monitoring_yaml.get("enable_grafana", True),
            enable_alerting=monitoring_yaml.get("enable_alerting", True),
            prometheus_port=int(self._get_env("PROMETHEUS_PORT", "9090")),
            grafana_port=int(self._get_env("GRAFANA_PORT", "3000"))
        )

    def load_security_config(self) -> SecurityConfig:
        """Load security configuration"""
        encryption_key_path = self._get_env("ENCRYPTION_KEY_PATH")

        return SecurityConfig(
            enable_encryption=self._get_env("ENABLE_DATA_ENCRYPTION", "true").lower() == "true",
            enable_audit_logging=True,
            encryption_key_path=Path(encryption_key_path) if encryption_key_path else None,
            key_rotation_days=90
        )

    def load_complete_config(self) -> SystemConfig:
        """
        Load complete system configuration

        Returns:
            SystemConfig object with all sub-configurations
        """
        config = SystemConfig(
            name=self.yaml_config.get("system", {}).get("name", "Enterprise Forensic Investigation System"),
            version=self.yaml_config.get("system", {}).get("version", "2.0.0"),
            log_level=self._get_env("LOG_LEVEL", "INFO"),
            log_file=Path(self._get_env("LOG_FILE", "logs/forensic_system.log"))
        )

        # Load API configurations
        api_names = ["uspto", "chainalysis", "opencorporates", "sec_edgar", "blockchain"]
        for api_name in api_names:
            try:
                config.apis[api_name] = self.load_api_config(api_name)
            except ConfigurationError as e:
                logger.warning(f"Could not load {api_name} API config: {e}")
                config.apis[api_name] = None

        # Load other configurations
        try:
            config.database = self.load_database_config()
        except ConfigurationError as e:
            logger.warning(f"Could not load database config: {e}")

        config.analysis = self.load_analysis_config()
        config.graph_analysis = self.load_graph_analysis_config()
        config.monitoring = self.load_monitoring_config()
        config.security = self.load_security_config()

        return config


# Global configuration instance
_config: Optional[SystemConfig] = None


def get_config() -> SystemConfig:
    """
    Get global configuration instance (singleton pattern)

    Returns:
        SystemConfig instance
    """
    global _config

    if _config is None:
        loader = ConfigLoader()
        _config = loader.load_complete_config()

    return _config


def reload_config() -> SystemConfig:
    """
    Reload configuration from files

    Returns:
        New SystemConfig instance
    """
    global _config
    loader = ConfigLoader()
    _config = loader.load_complete_config()
    return _config
