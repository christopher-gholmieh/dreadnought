# Written by: Christopher Gholmieh
# Imports:

# Pathlib:
from pathlib import Path

# Hashlib:
import hashlib


# Hash:
def acquire_hash(path_object: Path) -> str:
    # Validation:
    if path_object.is_dir():
        return "DIRECTORY"

    # Object:
    hash_object: hashlib._Hash = hashlib.sha256()

    # Logic:
    with open(path_object, "rb") as file:
        while chunk := file.read(1024 * 1024):
            hash_object.update(chunk)

    # Logic:
    return hash_object.hexdigest()
