# Written by: Christopher Gholmieh
# Imports:

# SQLite:
import sqlite3


# Writer:
class Writer:
    """
    This class is meant to take the information from the scanner's static methods, and write them to
    an SQLite database file for later comparison.
    """

    @staticmethod
    def construct_baseline(path: str, structure: dict[str, list[dict[str, str]] | list[str]]) -> None:
        # Variables (Assignment):
        # Connection:
        with sqlite3.connect(path) as connection:
            # Cursor:
            cursor: sqlite3.Cursor = connection.cursor()

            # Filesystem:
            cursor.execute("""
                CREATE TABLE filesystem (
                    path TEXT PRIMARY KEY,
                    permissions TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    group_name TEXT NOT NULL,
                    sha256sum TEXT NOT NULL
                )
            """)

            cursor.executemany(
                # Command:
                "INSERT INTO filesystem VALUES (?, ?, ?, ?, ?)",

                # Parameters:
                [(
                    record["path"],
                    record["permissions"],
                    record["owner"],
                    record["group"],
                    record["sha256sum"],
                ) for record in structure["filesystem"]]
            )

            # Packages:
            cursor.execute("""
                CREATE TABLE packages (
                    package TEXT PRIMARY KEY
                )
            """)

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
