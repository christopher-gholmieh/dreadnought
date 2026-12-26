# Written by: Christopher Gholmieh
# Imports:

# Pathlib:
from pathlib import Path

# Loguru:
from loguru import logger

# SQLite:
import sqlite3


# Writer:
class Database:
    """
    This class is meant to take the information from the scanner's static methods, and write them to
    an SQLite database file for later comparison. It will be able to serialize and deserialize data
    from the .sqlite database files for usage.
    """

    @staticmethod
    def construct_baseline(path: str, structure: dict[str, list[dict[str, str]] | list[str]]) -> None:
        """
        This function will not take action when a previous baseline with the same path already exists.
        Later, a function to overwrite one could be added given circumstantial necessity.
        """

        # Variables (Assignment):
        # Path:
        path_object: Path = Path(path)

        # Validation:
        if path_object.exists():
            # Logger:
            logger.error(f"Database.construct_baseline: path {path} already exists! Exiting..")

            # Logic:
            exit(1)

        # Connection:
        with sqlite3.connect(path) as connection:
            # Variables (Assignment):
            # Cursor:
            cursor: sqlite3.Cursor = connection.cursor()

            # Filesystem:
            cursor.execute("""
                CREATE TABLE filesystem (
                    path TEXT PRIMARY KEY,
                    permissions TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    group_name TEXT NOT NULL,
                    sha256sum TEXT NOT NULL,
                    capabilities TEXT NOT NULL,
                    attributes TEXT NOT NULL
                )
            """)

            cursor.executemany(
                # Command:
                "INSERT INTO filesystem VALUES (?, ?, ?, ?, ?, ?, ?)",

                # Parameters:
                [(
                    # Path:
                    record["path"],

                    # Permissions:
                    record["permissions"],

                    # Owner:
                    record["owner"],

                    # Group:
                    record["group"],

                    # Hash:
                    record["sha256sum"],

                    # Capabilities:
                    record["capabilities"],

                    # Attributes:
                    record["attributes"],
                ) for record in structure["filesystem"]]
            )

            # Packages:
            cursor.execute("CREATE TABLE packages (package TEXT PRIMARY KEY)")

            cursor.executemany(
                # Command:
                "INSERT INTO packages VALUES (?)",

                # Parameters:
                [(package, ) for package in structure["packages"]]
            )

            # Services:
            cursor.execute("""
                CREATE TABLE services (
                    service TEXT PRIMARY KEY,
                    active TEXT NOT NULL,
                    sub TEXT NOT NULL
                )
            """)

            cursor.executemany(
                # Command:
                "INSERT INTO services VALUES (?, ?, ?)",

                # Parameters:
                [tuple(service.split()) for service in structure["services"]]
            )

    @staticmethod
    def read_baseline(path: str) -> dict[str, list[dict[str, str]] | list[str]]:
        # Variables (Assignment):
        # Path:
        path_object: Path = Path(path)

        # Validation:
        if not path_object.exists():
            # Logger:
            logger.error(f"Database.read_baseline: path {path} does not exist! Exiting..")

            # Logic:
            exit(1)

        # Structure:
        structure: dict[str, list[dict[str, str]] | list[str]] = {
            # Filesystem:
            "filesystem": [],

            # Packages:
            "packages": [],

            # Services:
            "services": [],
        }

        # Connection:
        with sqlite3.connect(path) as connection:
            # Variables (Assignment):
            # Cursor:
            cursor: sqlite3.Cursor = connection.cursor()

            # Filesystem:
            cursor.execute("SELECT path, permissions, owner, group_name, sha256sum, capabilities, attributes FROM filesystem")

            # Records:
            filesystem: list[tuple[str, str, str, str, str]] = cursor.fetchall()

            # Processing:
            structure["filesystem"] = [
                {
                    # Path:
                    "path": record[0],

                    # Permissions:
                    "permissions": record[1],

                    # Owner:
                    "owner": record[2],

                    # Group:
                    "group": record[3],

                    # Hash:
                    "sha256sum": record[4],

                    # Capabilities:
                    "capabilities": record[5],

                    # Attributes:
                    "attributes": record[6],
                } for record in filesystem
            ]

            # Packages:
            cursor.execute("SELECT package FROM packages")

            # Records:
            packages: list[tuple[str]] = cursor.fetchall()

            # Processing:
            structure["packages"] = [package[0] for package in packages]

            # Services:
            cursor.execute("SELECT service, active, sub FROM services")

            # Records:
            services: list[tuple[str, str, str]] = cursor.fetchall()

            # Processing:
            structure["services"] = [f"{service} {active} {sub}" for service, active, sub in services]

        # Structure:
        return structure
