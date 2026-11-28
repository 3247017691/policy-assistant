from typing import Dict, Any
import os
from util import YamlLoader, get_project_root
from common import *

class ConfigManager:
    """Singlecaseconfigurationmanager toload,capture andmanageglobalconfiguration."""

    _instance = None
    _config = None  # GlobalConfiguration DictionaryafterStorageLoad

    def __new__(cls):
        """Singlecasemodeachieved,ensuringonlyoneglobal ConfigManager Examples"""
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
        return cls._instance

    def load_config(self, file_path="application.yml", default=None, required_keys=None):
        """Load YAML Profile andstore toglobalvariable _config. (required_keys (list, optional): Ithas toexist. key List)"""
        if self._config is None:
            self._config = YamlLoader.load(
                file_path=get_project_root() / file_path,
                default=default,
                required_keys=required_keys
            )
        return self._config

    def get_config(self) -> Dict[str, Any]:
        """
        Gets aglobalconfigurationdictionary.

        Raises:
            RuntimeError: IfConfiguration NotLoaded
        """
        if self._config is None:
            raise RuntimeError("Configuration notloaded,please callfirst load_config Methodology")
        return self._config

    def get(self, key_path: str, default=None):
        """Getconfigurationvaluesbased onpointsub-paths,e.g. 'database.host'."""
        if self._config is None:
            raise RuntimeError("Configuration notloaded,please callfirst load_config Methodology")

        keys = key_path.split('.')
        current = self._config

        try:

            for key in keys:
                current = current[key]


            if isinstance(current, str) and current.startswith("${") and current.endswith("}"):
                current = os.getenv(current[2:-1], default)

            return current
        except (KeyError, TypeError):
            return default


config_manager = ConfigManager()
config_manager.load_config()

if __name__ == "__main__":
    print(config_manager.get(SERVER_PORT)) # Output18089
    print(config_manager.get(SERVER_HOST)) # Output0.0.0.0
