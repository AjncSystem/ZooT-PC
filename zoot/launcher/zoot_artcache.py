# SPDX-License-Identifier: GPL-3.0-or-later
"""Art cache for ZooT-PC: caches game covers, icons, and other artwork for fast loading."""
import hashlib
import json
import os
import shutil
import threading
import time
from pathlib import Path

import zoot_logging as L
from PIL import Image
from zoot_launcher import SHIELD, ZDIR

# Cache directory
CACHE_DIR = ZDIR / "artcache"
CACHE_INDEX = CACHE_DIR / "index.json"
MAX_CACHE_SIZE_MB = 200  # Maximum cache size in MB
MAX_CACHE_AGE_DAYS = 90  # Maximum age of cache entries in days

# Supported image formats
SUPPORTED_FORMATS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")

# Cache entry structure:
# {
#     "source_hash": "sha256 of source file",
#     "cached_path": "relative path in cache",
#     "size": (width, height),
#     "created": timestamp,
#     "last_accessed": timestamp,
#     "type": "cover|icon|screenshot"
# }


def ensure_cache_dir():
    """Ensure the cache directory exists."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    (CACHE_DIR / "covers").mkdir(parents=True, exist_ok=True)
    (CACHE_DIR / "icons").mkdir(parents=True, exist_ok=True)
    (CACHE_DIR / "screenshots").mkdir(parents=True, exist_ok=True)


def load_index():
    """Load the cache index."""
    ensure_cache_dir()
    try:
        if CACHE_INDEX.exists():
            with open(CACHE_INDEX, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def save_index(index):
    """Save the cache index."""
    ensure_cache_dir()
    try:
        with open(CACHE_INDEX, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2)
    except Exception:
        pass


def calculate_file_hash(filepath):
    """Calculate SHA256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def get_cache_key(source_path, cache_type="cover"):
    """Generate a cache key for a source file."""
    source_hash = calculate_file_hash(source_path)
    return f"{cache_type}_{source_hash[:16]}"


def get_cached_art(source_path, cache_type="cover", target_size=None):
    """
    Get cached artwork, creating cache entry if needed.
    Returns: (cached_path, is_new) or (None, False) on failure.
    """
    try:
        ensure_cache_dir()
        index = load_index()
        cache_key = get_cache_key(source_path, cache_type)

        # Check if we have a valid cache entry
        if cache_key in index:
            entry = index[cache_key]
            cached_path = CACHE_DIR / entry["cached_path"]
            if cached_path.exists():
                # Verify source hasn't changed
                if entry["source_hash"] == calculate_file_hash(source_path):
                    # Update last accessed time
                    entry["last_accessed"] = time.time()
                    save_index(index)
                    L.logger.cache_operation("hit", cache_type, source_path, True)
                    return str(cached_path), False

        # Need to create/update cache entry
        result = create_cache_entry(source_path, cache_type, target_size)
        L.logger.cache_operation("create", cache_type, source_path, result is not None)
        return result, True
    except Exception:
        L.logger.cache_operation("error", cache_type, source_path, False)
        return None, False


def create_cache_entry(source_path, cache_type="cover", target_size=None):
    """Create a new cache entry for the source file."""
    try:
        source_path = Path(source_path)
        cache_key = get_cache_key(source_path, cache_type)

        # Determine target directory
        type_dirs = {
            "cover": "covers",
            "icon": "icons",
            "screenshot": "screenshots",
        }
        type_dir = type_dirs.get(cache_type, "covers")

        # Open and process image
        with Image.open(source_path) as img:
            img = img.convert("RGBA")

            # Resize if target_size specified
            if target_size:
                img.thumbnail(target_size, Image.LANCZOS)

            # Save to cache
            cached_filename = f"{cache_key}{source_path.suffix.lower()}"
            cached_path = CACHE_DIR / type_dir / cached_filename
            img.save(cached_path, "PNG")

        # Update index
        index = load_index()
        index[cache_key] = {
            "source_hash": calculate_file_hash(source_path),
            "cached_path": f"{type_dir}/{cached_filename}",
            "size": img.size,
            "created": time.time(),
            "last_accessed": time.time(),
            "type": cache_type,
        }
        save_index(index)

        return str(cached_path)
    except Exception:
        return None


def get_cover_cached(cover_path, target_size=None):
    """Get cached cover art."""
    return get_cached_art(cover_path, "cover", target_size)


def get_icon_cached(icon_path, target_size=None):
    """Get cached icon."""
    return get_cached_art(icon_path, "icon", target_size)


def clear_cache(cache_type=None):
    """Clear the art cache."""
    try:
        if cache_type:
            type_dirs = {
                "cover": "covers",
                "icon": "icons",
                "screenshot": "screenshots",
            }
            type_dir = type_dirs.get(cache_type)
            if type_dir:
                cache_path = CACHE_DIR / type_dir
                if cache_path.exists():
                    shutil.rmtree(cache_path)
                cache_path.mkdir(parents=True, exist_ok=True)
                # Update index
                index = load_index()
                index = {k: v for k, v in index.items() if v.get("type") != cache_type}
                save_index(index)
        else:
            # Clear all
            if CACHE_DIR.exists():
                shutil.rmtree(CACHE_DIR)
            ensure_cache_dir()
            save_index({})
    except Exception:
        pass


def get_cache_size():
    """Get total cache size in bytes."""
    total = 0
    try:
        for root, dirs, files in os.walk(CACHE_DIR):
            for f in files:
                fp = Path(root) / f
                total += fp.stat().st_size
    except Exception:
        pass
    return total


def cleanup_cache():
    """Clean up old cache entries and enforce size limits."""
    try:
        index = load_index()
        now = time.time()
        max_age = MAX_CACHE_AGE_DAYS * 86400
        max_size = MAX_CACHE_SIZE_MB * 1024 * 1024

        # Remove old entries
        to_remove = []
        for key, entry in index.items():
            if now - entry.get("last_accessed", 0) > max_age:
                to_remove.append(key)

        for key in to_remove:
            entry = index[key]
            cached_path = CACHE_DIR / entry["cached_path"]
            if cached_path.exists():
                cached_path.unlink(missing_ok=True)
            del index[key]

        # Check total size and remove oldest if over limit
        total_size = get_cache_size()
        if total_size > max_size:
            # Sort by last accessed (oldest first)
            sorted_entries = sorted(index.items(), key=lambda x: x[1].get("last_accessed", 0))
            for key, entry in sorted_entries:
                if total_size <= max_size:
                    break
                cached_path = CACHE_DIR / entry["cached_path"]
                if cached_path.exists():
                    size = cached_path.stat().st_size
                    cached_path.unlink(missing_ok=True)
                    total_size -= size
                del index[key]

        save_index(index)
    except Exception:
        pass


def preload_covers_async(callback=None):
    """Preload all user covers in background."""

    def work():
        try:
            cleanup_cache()
            # Preload user cover
            for cover_name in ("capa.png", "capa.jpg"):
                cover_path = ZDIR / cover_name
                if cover_path.exists():
                    get_cover_cached(cover_path, (360, 200))

            # Preload game icon
            for icon_name in ("icon.png", "icon.jpg", "game-icon.png", "game-icon.jpg"):
                icon_path = ZDIR / icon_name
                if icon_path.exists():
                    get_icon_cached(icon_path, (64, 64))

            # Preload shield
            if SHIELD.exists():
                get_cached_art(SHIELD, "cover", (150, 150))

            if callback:
                callback(True)
        except Exception:
            if callback:
                callback(False)

    threading.Thread(target=work, daemon=True).start()
