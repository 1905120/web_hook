"""
Singleton queue for managing items
"""
from typing import Any
import time


class SingletonQueue:
    """Singleton queue implementation"""
    
    _instance = None
    
    def __new__(cls):
        """Ensure only one instance exists (singleton pattern)"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize the queue"""
        if self._initialized:
            return
        
        self._queue = []
        self._initialized = True
    
    def add(self, item: Any) -> None:
        """
        Add item to queue
        
        Args:
            item: Item to add to queue
        """
        self._queue.append(item)
    
    def get(self, timeout: float = None) -> Any:
        """
        Get item from queue (FIFO) with timeout
        
        Args:
            timeout: Timeout in seconds (uses config if not provided)
        
        Returns:
            First item in queue
        
        Raises:
            IndexError: If queue is empty after timeout
        """
        # Import here to avoid circular imports
        from src.core.config import config
        
        actual_timeout = timeout if timeout is not None else config.cache_queue_timeout
        
        start_time = time.time()
        while time.time() - start_time < actual_timeout:
            if self._queue:
                return self._queue.pop(0)
            time.sleep(0.01)
        raise IndexError("Queue is empty")
    
    def peek(self) -> Any:
        """
        Peek at first item without removing
        
        Returns:
            First item in queue
        
        Raises:
            IndexError: If queue is empty
        """
        if not self._queue:
            raise IndexError("Queue is empty")
        return self._queue[0]
    
    def size(self) -> int:
        """Get queue size"""
        return len(self._queue)
    
    def is_empty(self) -> bool:
        """Check if queue is empty"""
        return len(self._queue) == 0
    
    def clear(self) -> None:
        """Clear all items from queue"""
        self._queue.clear()


# Global singleton instance
queue = SingletonQueue()

