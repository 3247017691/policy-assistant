import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class YamlLoader:
    """YAML Profileloader (confirmableconfigurationkeypath thatmustexist))"""

    @staticmethod
    def load(
            file_path: str | Path,
            default: Optional[Dict[str, Any]] = None,
            required_keys: Optional[list] = None
    ) -> Dict[str, Any]:
        """Load andVerify YAML Documentation (required_keys: List ofkeypaths thatmustexist,e.g. ['database.host')"""

        path = Path(file_path)  # Makesure thepath is... Path Object
        data = default.copy() if default else {}  # Initializedata,usedefaultvaluesfirst

        if path.exists():  # Tryreadingfilesif theyexist
            try:
                with path.open('r', encoding='utf-8') as f:
                    data = yaml.safe_load(f) or {}  # SafeLoad YAML, AvoidReturn None
            except yaml.YAMLError as e:  # YAML SyntaxError
                raise ValueError(f"YAML SyntaxError ({path}): {e}")
        elif default is None:

            raise FileNotFoundError(f"Profilemissing: {path}")

        if required_keys:
            missing = []  # Profileused torecordmissingentries
            for key_path in required_keys:
                keys = key_path.split('.')  # Supportembeddedpaths
                current = data
                for key in keys:

                    if isinstance(current, dict) and key in current:
                        current = current[key]  # Keep goingdeep.
                    else:
                        missing.append(key_path)
                        break  # Could notfinddirectjumpout
            if missing:
                raise KeyError(f"Missingnecessaryconfiguration: {', '.join(missing)}")

        return data  # Returns thefinalconfigurationdictionary


# try, config = YamlLoader.load(
