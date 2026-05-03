"""
Cache keys data class - defines all available cache keys used in the application
"""
from dataclasses import dataclass


@dataclass
class CacheKeys:
    """Data class containing all cache key constants"""
    
    # Authentication and user session
    LOGIN: str = "LOGIN"
    
    # Add more cache keys here as needed
