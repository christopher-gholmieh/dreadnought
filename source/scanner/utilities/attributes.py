# Written by: Christopher Gholmieh
# Imports:

# Pathlib:
from pathlib import Path

# Array:
from array import array

# Struct:
import struct

# Fcntl:
import fcntl

# Errno:
import errno

# Stat:
import stat

# OS:
import os


# Constants:
FS_IOC_GETFLAGS: int = 0x80006601 | (struct.calcsize("L") << 16)


# Attributes:
def acquire_attributes(path_object: Path) -> str:
    """
    The attributes are stored in hexadecimal representation.
    """

    # Variables (Assignment):
    # Mode:
    mode: int = path_object.stat().st_mode

    # Logic:
    if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
        return "UNSUPPORTED"

    try:
        # Variables (Assignment):
        # Descriptor:
        descriptor: int = os.open(path_object, os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC)

        # Logic:
        try:
            # Variables (Assignment):
            # Attributes:
            attributes: array = array("I", [0])

            # Filesystem:
            fcntl.ioctl(descriptor, FS_IOC_GETFLAGS, attributes, True)

            # Attributes:
            return f"0x{attributes[0]:08x}"

        finally:
            os.close(descriptor)

    except OSError as exception:
        # Unsupported:
        if exception.errno in (errno.ENOTTY, errno.EOPNOTSUPP):
            return "UNSUPPORTED"

        # Exception:
        raise
