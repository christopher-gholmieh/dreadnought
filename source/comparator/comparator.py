# Written by: Christopher Gholmieh
# Imports:

# Comparator:
class Comparator:
    """
    The comparator class contains static methods to compare clean and dirty systems
    to trace where potential malware and vulnerabilities can be remediated.
        * This is meant to be paired with the scanner and database class.
    """

    @staticmethod
    def compare_baselines(
        # System:
        system_structure: dict[str, list[dict[str, str]] | list[str]],

        # Baseline:
        baseline_structure: dict[str, list[dict[str, str]] | list[str]]
    ) -> dict[str, list]:
        # Variables (Assignment):
        # Results:
        results: dict[str, list] = {
            # Filesystem:
            "filesystem": [],

            # Packages:
            "packages": [],

            # Services:
            "services": [],
        }

        # System:
        # > Files:
        system_files: dict[str, dict[str, str]] = {record["path"]: record for record in system_structure["filesystem"]}

        # > Paths:
        system_paths: set[str] = set(system_files)

        # Baseline:
        # > Files:
        baseline_files: dict[str, dict[str, str]] = {record["path"]: record for record in baseline_structure["filesystem"]}

        # > Paths:
        baseline_paths: set[str] = set(baseline_files)

        # Added:
        for path in system_paths - baseline_paths:
            results["filesystem"].append({
                # Path:
                "path": path,

                # Status:
                "status": "added",
            })

        # Removed:
        for path in baseline_paths - system_paths:
            results["filesystem"].append({
                # Path:
                "path": path,

                # Status:
                "status": "removed",
            })

        # Modified:
        for path in system_paths & baseline_paths:
            # Variables (Assignment):
            # System:
            system_record = system_files[path]

            # Baseline:
            baseline_record = baseline_files[path]

            # Changes:
            changes: dict[str, tuple[str, str]] = {}

            # Processing:
            for attribute in (
                # Permissions:
                "permissions",

                # Owner:
                "owner",

                # Group:
                "group",

                # Hash:
                "sha256sum",

                # Capabilities:
                "capabilities",

                # Attributes:
                "attributes",
            ):
                if system_record[attribute] != baseline_record[attribute]:
                    changes[attribute] = (
                        # Baseline:
                        baseline_record[attribute],

                        # System:
                        system_record[attribute],
                    )

            # Logic:
            if changes:
                results["filesystem"].append({
                    # Path:
                    "path": path,

                    # Status:
                    "status": "modified",

                    # Changes:
                    "changes": changes,
                })

        # Variables (Assignment):
        # System:
        system_packages: set[str] = set(system_structure["packages"])

        # Baseline:
        baseline_packages: set[str] = set(baseline_structure["packages"])

        # Logic:
        for package in system_packages - baseline_packages:
            results["packages"].append({
                # Package:
                "package": package,

                # Status:
                "status": "installed",
            })

        for package in baseline_packages - system_packages:
            results["packages"].append({
                # Package:
                "package": package,

                # Status:
                "status": "removed",
            })

        # System:
        # > Services:
        system_services: dict[str, str] = {service.split()[0]: service for service in system_structure["services"]}

        # > Names:
        system_service_names: set[str] = set(system_services)

        # Baseline:
        # > Services:
        baseline_services: dict[str, str] = {service.split()[0]: service for service in baseline_structure["services"]}

        # > Names:
        baseline_service_names: set[str] = set(baseline_services)

        # Logic:
        for service in system_service_names - baseline_service_names:
            results["services"].append({
                # Service:
                "service": service,

                # Status:
                "status": "added",
            })

        for service in baseline_service_names - system_service_names:
            results["services"].append({
                # Service:
                "service": service,

                # Status:
                "status": "removed",
            })

        # Modified:
        for service in system_service_names & baseline_service_names:
            if system_services[service] != baseline_services[service]:
                results["services"].append({
                    # Service:
                    "service": service,

                    # Status:
                    "status": "modified",

                    # Baseline:
                    "baseline": baseline_services[service],

                    # System:
                    "system": system_services[service],
                })

        # Results:
        return results
