"""
Common utilities and paths
"""
import os
from pathlib import Path

# Get the parent directory of main.py (workspace root)
WORKSPACE_ROOT = Path(__file__).parent.parent.parent.absolute()

# Common paths
SRC_DIR = Path(__file__).parent.parent.absolute()
CORE_DIR = Path(__file__).parent.absolute()
TEMP_DIR = WORKSPACE_ROOT / "temp"
ADMIN_DIR = CORE_DIR / "admin"
SERVER_CAHE_SCHEMA = CORE_DIR / "server_cache" / "schema.json"
SERVER_CONFIG_FILE = ADMIN_DIR / "server_config.xml"
SYSTEM_FILE = ADMIN_DIR / "system.xml"
VARIABLE = ADMIN_DIR / "variables.xml"
DATAMODELS_DIR = SRC_DIR / "datamodels"

# Export as strings for compatibility
WORKSPACE_ROOT_STR = str(WORKSPACE_ROOT)
SRC_DIR_STR = str(SRC_DIR)
CORE_DIR_STR = str(CORE_DIR)
TEMP_DIR_STR = str(TEMP_DIR)
ADMIN_DIR_STR = str(ADMIN_DIR)
DATAMODELS_DIR_STR = str(DATAMODELS_DIR)

# Lock configuration
CACHE_LOCK_ENABLED = False
PROCESS_LOCK_ENABLED = True

# Timeout configuration (in seconds)
CACHE_LOCK_TIMEOUT = 60
PROCESS_LOCK_TIMEOUT = 60
CACHE_QUEUE_TIMEOUT = 1
PROCESS_QUEUE_TIMEOUT = 1
REQUEST_QUEUE_TIMEOUT = 5

# Backward compatibility aliases
THREAD_LOCK_ENABLED = CACHE_LOCK_ENABLED
THREAD_LOCK_TIMEOUT = CACHE_LOCK_TIMEOUT
THREAD_QUEUE_TIMEOUT = CACHE_QUEUE_TIMEOUT

# Server configuration
SERVER_IP = "127.0.0.1"
SERVER_PORT = 8000
SERVER_RELOAD = True
SERVER_WORKERS = 4

# Process request types
SYNC_BLOCK = "SYNC-BLOCK"
ASYNC_POLL = "ASYNC-POLL"
