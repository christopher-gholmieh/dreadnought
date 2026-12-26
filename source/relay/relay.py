
# Written by: Christopher Gholmieh
# Imports:

# Loguru:
from loguru import logger


# Relay:
class Relay:
    """
    This class is meant to relay the results of the comparator in a human-readable format.
        * It displays filesystem, package, and service changes individually.
        * The user must press Enter to proceed to the next section.
    """

    @staticmethod
    def relay_results(structure: dict[str, list]) -> None:
        # Variables (Assignment):
        # Sections:
        sections: list[tuple[str, str]] = [
            ("filesystem", "Filesystem Changes"),
            ("packages", "Package Changes"),
            ("services", "Service Changes"),
        ]

        # Processing:
        for category, title in sections:
            # Bar:
            print(f"\n{'=' * 60}")

            # Title:
            print(f"{title}")

            # Bar:
            print(f"{'=' * 60}")

            # Variables (Assignment):
            # Records:
            records: list[dict] = structure.get(category, [])

            # Logic:
            if not records:
                print("No changes detected.")
            else:
                # Processing:
                for index, record in enumerate(records, start=1):
                    print(f"\n[{index}/{len(records)}]")

                    # Filesystem:
                    if category == "filesystem":
                        # Variables (Assignment):
                        # Status:
                        status: str = record["status"]

                        # Format:
                        print(f"Path: {record['path']}")
                        print(f"Status: {status.upper()}")

                        # Logic:
                        if status == "modified":
                            # Attributes:
                            print("\nModified attributes:")

                            # Logic:
                            for attribute, values in record["changes"].items():
                                # Variables (Assignment):
                                # Baseline & System:
                                baseline, system = values

                                # Attribute:
                                print(f"  {attribute}:")

                                # Baseline:
                                print(f"    Baseline: {baseline}")

                                # Current:
                                print(f"    Current:  {system}")

                    # Packages:
                    elif category == "packages":
                        # Package:
                        print(f"Package: {record['package']}")

                        # Status:
                        print(f"Status: {record['status'].upper()}")

                    # Services:
                    elif category == "services":
                        # Service:
                        print(f"Service: {record['service']}")

                        # Status:
                        print(f"Status: {record['status'].upper()}")

                        # Logic:
                        if record["status"] == "modified":
                            # Baseline:
                            print(f"  Baseline: {record['baseline']}")

                            # Current:
                            print(f"  Current:  {record['system']}")

            # Input:
            if category != "services":
                input("\nPress Enter to continue...")

        # Bar:
        print(f"\n{'=' * 60}")

        # Completion:
        print("Comparison complete.")

        # Bar:
        print(f"{'=' * 60}")
