# Written by: Christopher Gholmieh
# Imports:

# Concurrent:
from concurrent.futures import ThreadPoolExecutor

# Subprocess:
import subprocess

# Utilities:
from .utilities import acquire_capabilities, acquire_permissions, acquire_attributes, acquire_hash

# Pathlib:
from pathlib import Path

# Loguru:
from loguru import logger

# OS:
import os


# Scanner:
class Scanner:
    """
    The scanner class contains static methods that scope information about
    the Linux-based operating system. The information will then be stored
    in a database for future use, or then compared to the current system.
        * This is an important utility for cybersecurity applications; one
        can compare a clean system with a clean baseline to a dirty system.

    Eventually, this could have support for more organized dataclasses pertaining to respective objects,
    such as the filesystem, packages, and services, depending on future usecases or organizational needs.
    """

    @staticmethod
    def scan_filesystem() -> list[dict[str, str]]:
        """
        This function should be able to acquire the permissions, owners, and hash of every file.
            * NOTE: Creating a hashlib instance per each thread is thread-safe, but sharing one
            across threads is not.

        Being the minimalist project that this is, it does not currently handle exceptions.
        That will possibly be changed later depending on circumstantial needs.
        """

        def create_record(path: str) -> dict[str, str] | None:
            # Variables (Assignment):
            # Path:
            path_object: Path = Path(path)

            # Record:
            try:
                record: dict[str, str] = {
                    # Path:
                    "path": path,

                    # Permissions:
                    "permissions": acquire_permissions(path_object),

                    # Owner:
                    "owner": path_object.owner(),

                    # Group:
                    "group": path_object.group(),

                    # Hash:
                    "sha256sum": acquire_hash(path_object),

                    # Capabilities:
                    "capabilities": acquire_capabilities(path_object),

                    # Attributes:
                    "attributes": acquire_attributes(path_object),
                }
            except (FileNotFoundError, PermissionError, OSError) as exception:
                # Logger:
                logger.warning(f"Failed to scan {path}: {exception}")

                # Logic:
                return None

            # Record:
            return record

        def scan_directory(directory: str) -> list[dict[str, str]]:
            # Variables (Assignment):
            # Records:
            records: list[dict[str, str]] = []

            # Logic:
            for root, directories, files in os.walk(directory):
                # Root:
                record = create_record(root)

                if record is not None:
                    records.append(record)

                # Files:
                for file in files:
                    # Variables (Assignment):
                    # Path:
                    path: str = os.path.join(root, file)

                    # Record:
                    record = create_record(path)

                    # Logic:
                    if record is not None:
                        records.append(record)

            # Records:
            return records 

        # Directories:
        directories: list[str] = ["/bin", "/boot", "/etc", "/lib64", "/lib", "/opt", "/sbin", "/srv", "/usr", "/var"]

        # Logic:
        with ThreadPoolExecutor(max_workers=4) as executor:
            # Variables (Assignment):
            # Results:
            results = executor.map(scan_directory, directories)

        return [
            record
                for directory_records in results
                for record in directory_records
        ] # NOTE: This is extremely hacky.. potentially revise this later.

    @staticmethod
    def scan_packages() -> list[str]:
        try:
            # Variables (Assignment):
            # Result:
            result: subprocess.CompletedProcess = subprocess.run(
                # Command:
                ["dpkg-query", "-f=${Package}\n", "-W"],

                # Encoding:
                encoding="utf-8",

                # Output:
                capture_output=True,

                # Check:
                check=True,

                # Text:
                text=True,
            )

            # Packages:
            packages: list[str] = result.stdout.splitlines()

            # Logic:
            return packages
        except subprocess.CalledProcessError:
            # Logger:
            logger.error("Scanner.scan_packages: dpkg-query -f='${Package}\\n' -W failed to run!")

            # Logic:
            exit(1)

    @staticmethod
    def scan_services() -> list[str]:
        try:
            # Variables (Assignment):
            # Result:
            result: subprocess.CompletedProcess = subprocess.run(
                # Command:
                ["systemctl", "list-units", "--type=service", "--all", "--no-pager", "--no-legend", "--plain"],

                # Encoding:
                encoding="utf-8",

                # Output:
                capture_output=True,

                # Check:
                check=True,

                # Text:
                text=True
            )

            # Services:
            services: list[str] = []

            # Processing:
            for line in result.stdout.splitlines():
                # Variables (Assignment):
                # Columns:
                columns: list[str] = line.split()

                if not (len(columns) >= 4):
                    continue

                # Logic:
                services.append(f"{columns[0]} {columns[2]} {columns[3]}")

            # Logic:
            return services
        except subprocess.CalledProcessError:
            # Logger:
            logger.error("Scanner.scan_services: systemctl list-units --type=service --all --no-pager --no-legend --plain failed to run!")

            # Logic:
            exit(1)