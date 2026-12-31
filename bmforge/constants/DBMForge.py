"""BMForge version, CMDB metadata, and installation defaults."""

from typing import Final


class DBMForge:
    VERSION: Final[str] = "0.40.2"
    CMDB_TYPE: Final[str] = "Application"
    CMDB_SUBTYPE: Final[str] = "Engineering Library"
    CMDB_SUPPLIER: Final[str] = "Nadim-Daniel"
    CMDB_CODENAME: Final[str] = "Yakushima"
    CMDB_COMPONENTS = ()
    CMDB_DATABASES = (("BMForge model", "bmforge"),)
    CMDB_NETWORK: Final[tuple[tuple[str, str, int], ...]] = ()
    BASE_DIR: Final[str] = "/opt/prod/bmforge"
