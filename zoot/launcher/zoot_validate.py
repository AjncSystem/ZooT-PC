# SPDX-License-Identifier: GPL-3.0-or-later
"""Game file validation for ZooT-PC: checksums, size checks, and format verification."""
import hashlib
import json
import os
from pathlib import Path

# Known good hashes for Ocarina of Time Switch 2 (Nintendo Switch 2 version)
# These are example hashes - in practice, these would be populated with actual known good hashes
KNOWN_GAME_HASHES: dict[str, dict[str, str | int]] = {
    # Format: 'sha256': {'title_id': '0400486024DEC000',
    # 'name': 'The Legend of Zelda: Ocarina of Time (Switch 2)', 'size': 123456789}
    # Users can add their own known good hashes to user/zoot/known_hashes.json
}

# Minimum and maximum expected sizes for game files (in bytes)
MIN_GAME_SIZE = 100 * 1024 * 1024  # 100 MB minimum
MAX_GAME_SIZE = 50 * 1024 * 1024 * 1024  # 50 GB maximum

# Valid game extensions
VALID_EXTENSIONS = (".nup", ".nx", ".nsp", ".xci")

# Title ID for Ocarina of Time Switch 2
TITLE_ID = "0400486024DEC000"


def calculate_sha256(filepath, progress_callback=None, chunk_size=1024 * 1024):
    """Calculate SHA256 hash of a file with optional progress callback."""
    sha256 = hashlib.sha256()
    total_size = os.path.getsize(filepath)
    processed = 0

    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            sha256.update(chunk)
            processed += len(chunk)
            if progress_callback:
                progress_callback(processed, total_size)

    return sha256.hexdigest()


def validate_game_file(filepath):
    """
    Validate a game file.
    Returns: (is_valid, error_message, info_dict)
    """
    path = Path(filepath)

    # Check if file exists
    if not path.exists():
        return False, "File does not exist", {}

    # Check extension
    if path.suffix.lower() not in VALID_EXTENSIONS:
        return False, f'Invalid file extension. Expected one of: {", ".join(VALID_EXTENSIONS)}', {}

    # Check file size
    size = path.stat().st_size
    if size < MIN_GAME_SIZE:
        min_mb = MIN_GAME_SIZE / (1024 * 1024)
        size_mb = size / (1024 * 1024)
        return (
            False,
            f"File too small ({size_mb:.1f} MB). Minimum expected: {min_mb:.1f} MB",
            {"size": size},
        )
    if size > MAX_GAME_SIZE:
        max_gb = MAX_GAME_SIZE / (1024 * 1024 * 1024)
        size_gb = size / (1024 * 1024 * 1024)
        return (
            False,
            f"File too large ({size_gb:.1f} GB). Maximum expected: {max_gb:.1f} GB",
            {"size": size},
        )

    # Check if it's a known hash (optional)
    # This would require calculating the hash which can be slow for large files
    # So we make it optional and cache results

    return True, "File appears valid", {"size": size, "extension": path.suffix.lower()}


def load_known_hashes():
    """Load known good hashes from user config."""
    try:
        from zoot_launcher import ZDIR

        hash_file = ZDIR / "known_hashes.json"
        if hash_file.exists():
            with open(hash_file, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def save_known_hash(hashes):
    """Save known good hashes to user config."""
    try:
        from zoot_launcher import ZDIR

        ZDIR.mkdir(parents=True, exist_ok=True)
        hash_file = ZDIR / "known_hashes.json"
        with open(hash_file, "w", encoding="utf-8") as f:
            json.dump(hashes, f, indent=2)
    except Exception:
        pass


def verify_game_hash(filepath, known_hashes=None):
    """
    Verify game file against known hashes.
    Returns: (is_verified, message, hash_value)
    """
    if known_hashes is None:
        known_hashes = load_known_hashes()

    # Calculate hash
    file_hash = calculate_sha256(filepath)

    # Check against known hashes
    for hash_val, info in known_hashes.items():
        if hash_val.lower() == file_hash.lower():
            return True, f'Verified: {info.get("name", "Known game")}', file_hash

    # Not in known hashes - offer to add it
    return False, "Hash not in known database. Calculate and add?", file_hash


def add_game_hash(filepath, name=None):
    """Calculate and save a game file hash to the known hashes database."""
    file_hash = calculate_sha256(filepath)
    hashes = load_known_hashes()

    if name is None:
        name = Path(filepath).stem

    hashes[file_hash] = {
        "title_id": TITLE_ID,
        "name": name,
        "size": os.path.getsize(filepath),
        "extension": Path(filepath).suffix.lower(),
    }

    save_known_hash(hashes)
    return file_hash


def quick_validate(filepath):
    """Quick validation without hash calculation - just extension and size."""
    path = Path(filepath)

    if not path.exists():
        return False, "File does not exist"

    if path.suffix.lower() not in VALID_EXTENSIONS:
        return False, f"Invalid extension: {path.suffix}"

    size = path.stat().st_size
    if size < MIN_GAME_SIZE:
        return False, f"File too small: {size / (1024 * 1024):.1f} MB"

    if size > MAX_GAME_SIZE:
        return False, f"File too large: {size / (1024 * 1024 * 1024):.1f} GB"

    return True, "OK"
