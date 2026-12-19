"""Resolve an explicit, non-secret database connection configuration."""

import json
import os
from pathlib import Path


class Configuration:
    def __init__(self, path):
        self.path = Path(path).resolve()
        settings = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(settings, dict) or set(settings) != {"database"}:
            raise ValueError(f"{self.path}: expected one 'database' object")
        database = settings["database"]
        required = {"host", "port", "database", "user", "password_env"}
        if not isinstance(database, dict) or not required <= database.keys():
            raise ValueError(f"{self.path}: database requires {sorted(required)}")
        transport = "unix_socket" if "unix_socket" in database else "ssl_ca"
        if database.keys() != required | {transport}:
            raise ValueError(f"{self.path}: specify exactly one of database.ssl_ca or database.unix_socket")
        for key in required - {"port"}:
            if not isinstance(database[key], str) or not database[key].strip():
                raise ValueError(f"{self.path}: database.{key} must be a nonempty string")
        if type(database["port"]) is not int or not 1 <= database["port"] <= 65535:
            raise ValueError(f"{self.path}: database.port must be an integer from 1 to 65535")
        if not isinstance(database[transport], str) or not Path(database[transport]).is_absolute():
            raise ValueError(f"{self.path}: database.{transport} must be an absolute path")
        variable = database["password_env"]
        if variable not in os.environ:
            raise ValueError(f"{self.path}: set the password environment variable {variable}")
        self.database = {key: value for key, value in database.items() if key != "password_env"}
        self.database["password"] = os.environ[variable]

