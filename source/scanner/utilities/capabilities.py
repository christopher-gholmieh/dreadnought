# Written by: Christopher Gholmieh
# Imports:

# Pathlib:
from pathlib import Path

# Errno:
import errno

# OS:
import os


# Capabilities:
def acquire_capabilities(path_object: Path) -> str:
    """
    The capabilities are stored in hexadecimal representation.
    """

    try:
        # Variables (Assignment):
        # Capabilities:
        capabilities: bytes = os.getxattr(path_object, "security.capability")

        # Hex:
        return capabilities.hex()

    except OSError as exception:
        # None:
        if exception.errno == errno.ENODATA:
            return "NONE"

        # Unsupported:
        if exception.errno == errno.EOPNOTSUPP:
            return "UNSUPPORTED"

        # Exception:
        raise
