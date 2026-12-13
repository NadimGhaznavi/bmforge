"""BMForge version, CMDB metadata, and installation defaults."""

from typing import Final


class DBMForge:
    VERSION: Final[str] = "0.23.1"
    CMDB_TYPE: Final[str] = "Application"
    CMDB_SUBTYPE: Final[str] = "Engineering Library Browser"
    CMDB_SUPPLIER: Final[str] = "Nadim-Daniel"
    CMDB_CODENAME: Final[str] = "Feat: Unified prototype for ZMQ"
    CMDB_COMPONENTS = ()
    CMDB_DATABASES = (("BMForge model", "bmforge"),)
    CMDB_NETWORK: Final[tuple[tuple[str, str, int], ...]] = ()
    BASE_DIR: Final[str] = "/opt/prod/bmforge"
