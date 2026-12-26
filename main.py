# Written by: Christopher Gholmieh
# Imports:

# Datetime:
from datetime import datetime

# Argparse:
import argparse

# Pathlib:
from pathlib import Path

# Loguru:
from loguru import logger

# Source:
from source import Comparator, Database, Scanner, Relay


# Functions:
def validate_arguments(arguments: argparse.Namespace) -> None:
    """
    This function is meant to validate the arguments parsed by
    the argument parser. If neither compare or scan were supplied,
    then no action will occur, hence exiting the program.
        * This is not how the program is meant to be used.
    """

    if (arguments.compare or arguments.scan) is None:
        # Logger:
        logger.error("validate_arguments: Neither --compare (-c) nor --scan (-s) were supplied.")

        # Logic:
        exit(1)

def acquire_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def configure_logging() -> None:
    """
    This function configures Loguru to write logging information
    to a timestamped file instead of the terminal where everything becomes clogged
    and difficult to read.
    """

    # Variables (Assignment):
    # Directory:
    log_directory: Path = Path("logs")

    # Variables (Assignment):
    # Timestamp:
    timestamp: str = acquire_timestamp() 

    # Path:
    log_path: Path = log_directory / f"{timestamp}.log"

    # Logger:
    logger.remove()

    # Configuration:
    logger.add(
        # Log:
        str(log_path),

        # Level:
        level="DEBUG",

        # Encoding:
        encoding="utf-8",

        # Format:
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | {name}:{function}:{line} - {message}",
    )


# Program:
if __name__ == "__main__":
    """
    NOTE: Both arguments (--compare, --scan) take string arguments.
        * However, --scan's string argument is optional. It will autogenerate
        a file path if none is provided.

        * The --compare argument must have a string argument supplied, so it knows
        which baseline to compare the system to.
    """

    # Logging:
    configure_logging()

    # Variables (Assignment):
    # Parser:
    argument_parser: argparse.ArgumentParser = argparse.ArgumentParser()

    # Parameters:
    argument_parser.add_argument("--compare", "-c", type=str)
    argument_parser.add_argument("--scan", "-s", type=str, nargs="?", const=f"database/{acquire_timestamp()}.sqlite")

    # Arguments:
    arguments: argparse.Namespace = argument_parser.parse_args()

    # Validation:
    validate_arguments(arguments)

    # Comparison:
    if arguments.compare:
        # Logger:
        logger.debug("__main__: Compare argument invoked!")

        # Variables (Assignment):
        # Structure:
        system_structure: dict[str, list[dict[str, str]] | list[str]] = {
            # Filesystem:
            "filesystem": Scanner.scan_filesystem(),

            # Packages:
            "packages": Scanner.scan_packages(),

            # Services:
            "services": Scanner.scan_services()
        }

        # Structure:
        baseline_structure: dict[str, list[dict[str, str]] | list[str]] = Database.read_baseline(arguments.compare)

        # Logic:
        results: dict[str, list] = Comparator.compare_baselines(system_structure, baseline_structure)

        # Relay:
        Relay.relay_results(results)

    # Scan:
    if arguments.scan:
        # Logger:
        logger.debug("__main__: Scan argument invoked!")

        # Variables (Assignment):
        # Structure:
        structure: dict[str, list[dict[str, str]] | list[str]] = {
            # Filesystem:
            "filesystem": Scanner.scan_filesystem(),

            # Packages:
            "packages": Scanner.scan_packages(),

            # Services:
            "services": Scanner.scan_services()
        }

        # Logic:
        Database.construct_baseline(arguments.scan, structure)
