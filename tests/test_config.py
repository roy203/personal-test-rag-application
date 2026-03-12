import os
import pytest
from unittest.mock import patch


def test_config_loads_env_variables():
    """Config loads sandbox_api_key and sandbox_api_secret from .env."""
    from app.config import get_settings

    settings = get_settings()
    assert settings.sandbox_api_key is not None
    assert len(settings.sandbox_api_key) > 0
    assert settings.sandbox_api_secret is not None
    assert len(settings.sandbox_api_secret) > 0


def test_config_has_sensible_defaults():
    """Config provides correct default values for optional settings."""
    from app.config import get_settings

    settings = get_settings()
    assert settings.openai_model == "gpt-4o-mini"
    assert settings.embedding_model == "text-embedding-3-small"
    assert settings.chroma_persist_dir == "./chroma_db"
    assert settings.log_file == "logs/copilot.log"


def test_get_settings_returns_same_instance():
    """get_settings() returns the same singleton instance."""
    from app.config import get_settings

    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2
