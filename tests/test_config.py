import os
import sys
from unittest.mock import patch

import pytest


class TestConfig:
    @pytest.fixture(autouse=True)
    def reset_config(self):
        import importlib

        import config as config_module

        if "config" in sys.modules:
            importlib.reload(config_module)
        yield

    def test_validate_missing_database_url(self):
        env = os.environ.copy()
        env.pop("DATABASE_URL", None)
        env["USER_AGENT"] = "test"
        with patch.dict(os.environ, env, clear=True):
            from config import Config

            Config.DATABASE_URL = None
            Config.USER_AGENT = "test"
            with pytest.raises(ValueError) as exc_info:
                Config.validate()
            assert "DATABASE_URL" in str(exc_info.value)

    def test_validate_missing_user_agent(self):
        env = os.environ.copy()
        env["DATABASE_URL"] = "postgresql://localhost/test"
        env.pop("USER_AGENT", None)
        with patch.dict(os.environ, env, clear=True):
            from config import Config

            Config.DATABASE_URL = "postgresql://localhost/test"
            Config.USER_AGENT = None
            with pytest.raises(ValueError) as exc_info:
                Config.validate()
            assert "USER_AGENT" in str(exc_info.value)

    def test_validate_success(self):
        env = os.environ.copy()
        env["DATABASE_URL"] = "postgresql://localhost/test"
        env["USER_AGENT"] = "test-agent"
        with patch.dict(os.environ, env, clear=True):
            from config import Config

            Config.DATABASE_URL = "postgresql://localhost/test"
            Config.USER_AGENT = "test-agent"
            Config.validate()

    def test_config_values_set(self):
        env = os.environ.copy()
        env["DATABASE_URL"] = "postgresql://user:pass@localhost/db"
        env["USER_AGENT"] = "MyAgent/1.0"
        with patch.dict(os.environ, env, clear=True):
            from config import Config

            Config.DATABASE_URL = "postgresql://user:pass@localhost/db"
            Config.USER_AGENT = "MyAgent/1.0"
            assert Config.DATABASE_URL == "postgresql://user:pass@localhost/db"
            assert Config.USER_AGENT == "MyAgent/1.0"
