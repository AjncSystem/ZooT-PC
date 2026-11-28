# SPDX-License-Identifier: GPL-3.0-or-later
"""Structured logging for ZooT-PC launcher: JSON logs with rotation and levels."""
import json
import logging
import logging.handlers
import sys
import threading
import time

from zoot_launcher import ZDIR

# Log file path
LOG_FILE = ZDIR / "launcher.log"
LOG_MAX_BYTES = 5 * 1024 * 1024  # 5 MB
LOG_BACKUP_COUNT = 3

# Custom log levels
LAUNCHER_START = 25
LAUNCHER_STOP = 26
GAME_START = 27
GAME_STOP = 28
GAME_ERROR = 29
SETTINGS_CHANGE = 30
UPDATE_CHECK = 31
UPDATE_DOWNLOAD = 32
UPDATE_INSTALL = 33
CACHE_OPERATION = 34
VALIDATION = 35

logging.addLevelName(LAUNCHER_START, "LAUNCHER_START")
logging.addLevelName(LAUNCHER_STOP, "LAUNCHER_STOP")
logging.addLevelName(GAME_START, "GAME_START")
logging.addLevelName(GAME_STOP, "GAME_STOP")
logging.addLevelName(GAME_ERROR, "GAME_ERROR")
logging.addLevelName(SETTINGS_CHANGE, "SETTINGS_CHANGE")
logging.addLevelName(UPDATE_CHECK, "UPDATE_CHECK")
logging.addLevelName(UPDATE_DOWNLOAD, "UPDATE_DOWNLOAD")
logging.addLevelName(UPDATE_INSTALL, "UPDATE_INSTALL")
logging.addLevelName(CACHE_OPERATION, "CACHE_OPERATION")
logging.addLevelName(VALIDATION, "VALIDATION")


class StructuredFormatter(logging.Formatter):
    """Formatter that outputs JSON structured logs."""

    def format(self, record):
        log_entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(record.created)),
            "timestamp_ms": int(record.created * 1000) % 1000,
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Add extra fields if present
        if hasattr(record, "extra_data"):
            log_entry["data"] = record.extra_data

        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, ensure_ascii=False)


class HumanFormatter(logging.Formatter):
    """Human-readable formatter for console output."""

    def format(self, record):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(record.created))
        level = record.levelname
        msg = record.getMessage()

        # Add extra data if present
        extra = ""
        if hasattr(record, "extra_data"):
            extra = f" | {json.dumps(record.extra_data, ensure_ascii=False)}"

        return f"{timestamp} [{level:14}] {msg}{extra}"


class LauncherLogger:
    """Structured logger for the ZooT-PC launcher."""

    def __init__(self, name="ZooT-PC"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        self._lock = threading.Lock()
        self._initialized = False

    def initialize(self, console_level=logging.INFO, file_level=logging.DEBUG):
        """Initialize the logger with handlers."""
        with self._lock:
            if self._initialized:
                return

            # Clear existing handlers
            self.logger.handlers.clear()

            # Console handler (human readable)
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(console_level)
            console_handler.setFormatter(HumanFormatter())
            self.logger.addHandler(console_handler)

            # File handler (JSON structured with rotation)
            try:
                ZDIR.mkdir(parents=True, exist_ok=True)
                file_handler = logging.handlers.RotatingFileHandler(
                    LOG_FILE, maxBytes=LOG_MAX_BYTES, backupCount=LOG_BACKUP_COUNT, encoding="utf-8"
                )
                file_handler.setLevel(file_level)
                file_handler.setFormatter(StructuredFormatter())
                self.logger.addHandler(file_handler)
            except OSError:
                pass  # If we can't write to file, just use console

            self._initialized = True

    def _log(self, level, message, extra_data=None, exc_info=False):
        """Internal log method."""
        if not self._initialized:
            self.initialize()

        extra = {"extra_data": extra_data} if extra_data else {}
        self.logger.log(level, message, extra=extra, exc_info=exc_info)

    # Standard levels
    def debug(self, message, extra_data=None):
        self._log(logging.DEBUG, message, extra_data)

    def info(self, message, extra_data=None):
        self._log(logging.INFO, message, extra_data)

    def warning(self, message, extra_data=None):
        self._log(logging.WARNING, message, extra_data)

    def error(self, message, extra_data=None, exc_info=False):
        self._log(logging.ERROR, message, extra_data, exc_info)

    def critical(self, message, extra_data=None, exc_info=False):
        self._log(logging.CRITICAL, message, extra_data, exc_info)

    # Custom levels
    def launcher_start(self, version, extra_data=None):
        data = {"version": version}
        if extra_data:
            data.update(extra_data)
        self._log(LAUNCHER_START, "Launcher started", data)

    def launcher_stop(self, reason="normal", extra_data=None):
        data = {"reason": reason}
        if extra_data:
            data.update(extra_data)
        self._log(LAUNCHER_STOP, "Launcher stopped", data)

    def game_start(self, game_path, settings, extra_data=None):
        data = {"game_path": game_path, "settings": settings}
        if extra_data:
            data.update(extra_data)
        self._log(GAME_START, "Game started", data)

    def game_stop(self, exit_code, duration, extra_data=None):
        data = {"exit_code": exit_code, "duration_seconds": duration}
        if extra_data:
            data.update(extra_data)
        self._log(GAME_STOP, "Game stopped", data)

    def game_error(self, error, extra_data=None):
        data = {"error": str(error)}
        if extra_data:
            data.update(extra_data)
        self._log(GAME_ERROR, "Game error", data, exc_info=True)

    def settings_change(self, key, old_value, new_value, extra_data=None):
        data = {"key": key, "old_value": old_value, "new_value": new_value}
        if extra_data:
            data.update(extra_data)
        self._log(SETTINGS_CHANGE, f"Setting changed: {key}", data)

    def update_check(self, current_version, latest_version, has_update, extra_data=None):
        data = {"current_version": current_version, "latest_version": latest_version, "has_update": has_update}
        if extra_data:
            data.update(extra_data)
        self._log(UPDATE_CHECK, "Update check", data)

    def update_download(self, version, url, size, extra_data=None):
        data = {"version": version, "url": url, "size_bytes": size}
        if extra_data:
            data.update(extra_data)
        self._log(UPDATE_DOWNLOAD, "Update download started", data)

    def update_install(self, version, success, extra_data=None):
        data = {"version": version, "success": success}
        if extra_data:
            data.update(extra_data)
        self._log(UPDATE_INSTALL, "Update install", data)

    def cache_operation(self, operation, cache_type, path, success, extra_data=None):
        data = {"operation": operation, "cache_type": cache_type, "path": str(path), "success": success}
        if extra_data:
            data.update(extra_data)
        self._log(CACHE_OPERATION, f"Cache {operation}: {cache_type}", data)

    def validation(self, file_path, validation_type, result, extra_data=None):
        data = {"file_path": str(file_path), "validation_type": validation_type, "result": result}
        if extra_data:
            data.update(extra_data)
        self._log(VALIDATION, f"Validation {validation_type}: {result}", data)


# Global logger instance
logger = LauncherLogger()


def init_logging(console_level=logging.INFO, file_level=logging.DEBUG):
    """Initialize the global logger."""
    logger.initialize(console_level, file_level)


def get_logger():
    """Get the global logger instance."""
    return logger
