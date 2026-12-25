# Written by: Christopher Gholmieh
# Imports:

# Pathlib:
from pathlib import Path

# Stat:
import stat


# Permissions:
def acquire_permissions(path_object: Path) -> str:
    # Variables (Assignment):
    # Mode:
    mode: int = stat.S_IMODE(path_object.stat().st_mode)

    # Octal:
    return oct(mode)
