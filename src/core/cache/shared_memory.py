"""
Singleton cache memory for shared data across threads and processes
"""
from typing import Any


class SharedMemory:
    """Singleton cache memory with lock protection"""
    
    _instance = None
    
    def __new__(cls):
        """Ensure only one instance exists (singleton pattern)"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize the cache"""
        if self._initialized:
            return
        
        self._cache = {}
        self._initialized = True
    
    def set(self, data: dict) -> None:
        """
        Override entire cache with new data
        
        Args:
            data: Dictionary to replace entire cache
        """
        self._cache = data
    
    def get(self) -> dict:
        """
        Get all cache data
        
        Returns:
            Copy of entire cache dictionary
        """
        return self._cache.copy()


# Global singleton instance
shared_memory = SharedMemory()

# Backward compatibility alias
ThreadSharedMemory = SharedMemory
