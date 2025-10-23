"""
Tests for configuration management
"""

import pytest
from pathlib import Path
import os

from forensic_system.config import ConfigLoader, APIConfig, ConfigurationError


class TestConfigLoader:
    """Test configuration loading"""

    def test_load_yaml_config(self, tmp_path):
        """Test loading YAML configuration"""
        config_content = """
system:
  name: "Test System"
  version: "1.0.0"

analysis:
  parameters:
    max_cycles: 100
    max_concurrent_tasks: 5
"""
        config_file = tmp_path / "config.yaml"
        config_file.write_text(config_content)

        loader = ConfigLoader(config_file=config_file)
        assert loader.yaml_config["system"]["name"] == "Test System"
        assert loader.yaml_config["analysis"]["parameters"]["max_cycles"] == 100

    def test_missing_api_key_raises_error(self, tmp_path):
        """Test that missing API key raises error"""
        config_content = """
data_sources:
  apis:
    test_api:
      enabled: true
      timeout: 30
"""
        config_file = tmp_path / "config.yaml"
        config_file.write_text(config_content)

        # Clear any existing TEST_API_API_KEY
        old_key = os.environ.pop("TEST_API_API_KEY", None)

        try:
            loader = ConfigLoader(config_file=config_file)

            with pytest.raises(ConfigurationError, match="API key.*not found"):
                loader.load_api_config("test_api")

        finally:
            # Restore old key if it existed
            if old_key:
                os.environ["TEST_API_API_KEY"] = old_key

    def test_api_config_from_env(self, tmp_path, monkeypatch):
        """Test loading API config from environment variables"""
        config_content = """
data_sources:
  apis:
    test_api:
      enabled: true
      timeout: 30
"""
        config_file = tmp_path / "config.yaml"
        config_file.write_text(config_content)

        # Set environment variables
        monkeypatch.setenv("TEST_API_API_KEY", "test_key_123")
        monkeypatch.setenv("TEST_API_BASE_URL", "https://api.example.com")

        loader = ConfigLoader(config_file=config_file)
        api_config = loader.load_api_config("test_api")

        assert api_config.api_key == "test_key_123"
        assert api_config.base_url == "https://api.example.com"
        assert api_config.timeout == 30
        assert api_config.enabled is True


class TestAPIConfig:
    """Test API configuration dataclass"""

    def test_valid_api_config(self):
        """Test creating valid API config"""
        config = APIConfig(
            api_key="valid_key",
            base_url="https://api.example.com",
            timeout=30
        )

        assert config.api_key == "valid_key"
        assert config.base_url == "https://api.example.com"
        assert config.timeout == 30

    def test_invalid_api_key_raises_error(self):
        """Test that invalid API key raises error"""
        with pytest.raises(ConfigurationError):
            APIConfig(
                api_key="your_api_key_here",  # Invalid placeholder
                base_url="https://api.example.com"
            )
