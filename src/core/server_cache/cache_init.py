"""
Cache initialization - loads schema and initializes cache with defaults
"""
import json
import os
from pathlib import Path
from typing import Dict, Any


def load_schema() -> Dict[str, Any]:
    """
    Load cache schema from schema.json
    
    Returns:
        Schema dictionary
    """
    from src.core.common import SERVER_CAHE_SCHEMA
    from src.core.io import read

    schema_path = Path(SERVER_CAHE_SCHEMA)

    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")
    
    result = read(schema_path.name, schema_path.parent)
    
    if result['status'] != 'success':
        raise RuntimeError(f"Failed to read schema: {result['error']}")
    
    schema_data = result['data']['content']

    return schema_data.get('cache')


def initialize_cache_with_schema() -> Dict[str, Any]:
    """
    Initialize cache with default values from schema
    
    Returns:
        Initialized cache dictionary with defaults
    """
    schema = load_schema()
    cache = {}
    
    for key, config in schema.items():
        if "default" in config:
            cache[key] = config["default"]
        elif config.get("required", False):
            # For required fields without defaults, use None
            cache[key] = None
    
    return cache


def validate_cache_item(key: str, value: Any) -> bool:
    """
    Validate cache item against schema
    
    Args:
        key: Cache key
        value: Cache value
    
    Returns:
        True if valid, False otherwise
    """
    schema = load_schema()
    
    if key not in schema:
        return False
    
    item_schema = schema[key]
    expected_type = item_schema.get("type")
    
    # Type validation
    if expected_type == "string" and not isinstance(value, str):
        return False
    elif expected_type == "integer" and not isinstance(value, int):
        return False
    elif expected_type == "boolean" and not isinstance(value, bool):
        return False
    elif expected_type == "object" and not isinstance(value, dict):
        return False
    
    return True


def validate_system_config_item(key: str, value: Any) -> bool:
    """
    Validate system-config item against schema
    
    Args:
        key: Config key (e.g., 'server-ip', 'server-port')
        value: Config value
    
    Returns:
        True if valid, False otherwise
    """
    schema = load_schema()
    
    if "system-config" not in schema:
        return False
    
    system_config_schema = schema["system-config"].get("properties", {})
    
    if key not in system_config_schema:
        return False
    
    item_schema = system_config_schema[key]
    expected_type = item_schema.get("type")
    
    # Type validation
    if expected_type == "string" and not isinstance(value, str):
        return False
    elif expected_type == "integer" and not isinstance(value, int):
        return False
    elif expected_type == "boolean" and not isinstance(value, bool):
        return False
    elif expected_type == "object" and not isinstance(value, dict):
        return False
    
    return True


def get_schema_info(key: str) -> Dict[str, Any]:
    """
    Get schema information for a cache key
    
    Args:
        key: Cache key
    
    Returns:
        Schema info for the key
    """
    schema = load_schema()
    return schema.get(key, {})
