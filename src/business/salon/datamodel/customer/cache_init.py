"""
Cache initialization - loads schema and initializes cache with defaults
"""
import json
import os
from pathlib import Path
from typing import Dict, Any


def load_schema(path) -> Dict[str, Any]:
    
    from src.core.io import read

    schema_path = Path(path)

    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")
    
    result = read(schema_path.name, schema_path.parent)
    
    if result['status'] != 'success':
        raise RuntimeError(f"Failed to read schema: {result['error']}")
    
    schema_data = result['data']['content']

    return schema_data


def initialize_cache_with_schema(path) -> Dict[str, Any]:
    """
    Initialize cache with default values from schema
    
    Returns:
        Initialized cache dictionary with defaults
    """
    schema = load_schema(path)
    cache = {}
    
    for key, config in schema.items():
        if "default" in config:
            cache[key] = config["default"]
        elif config.get("required", False):
            # For required fields without defaults, use None
            cache[key] = None
    
    return cache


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
