"""
Worker implementations - cache worker and process worker
"""
import threading
import multiprocessing
from typing import Callable, Any, Dict
from src.core.queue.manage_queue import (
    get_from_queue_cache,
    get_from_queue_process,
)


class CacheWorker:
    """Cache-based worker that processes items from queue"""
    
    def __init__(self, worker_id: str):
        """
        Initialize cache worker
        
        Args:
            worker_id: Unique identifier for worker
        """
        self.worker_id = worker_id
        self.thread = None
        self.running = False
    
    def start(self) -> None:
        """Start the cache worker"""
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=False)
        self.thread.start()
    
    def stop(self) -> None:
        """Stop the cache worker"""
        self.running = False
        if self.thread:
            self.thread.join()
    
    def _run(self) -> None:
        """Worker loop - continuously process items from queue"""
        while self.running:
            try:
                item = get_from_queue_cache()
                result = self._execute_task(item)
                print(f"[CacheWorker {self.worker_id}] Executed: {item.get('function', 'unknown')} -> {result}")
            except IndexError:
                # Queue is empty, continue
                continue
            except Exception as e:
                print(f"[CacheWorker {self.worker_id}] Error: {str(e)}")
    
    @staticmethod
    def _execute_task(item: Dict) -> Any:
        """
        Execute task from queue item
        
        Args:
            item: Dictionary with 'function' and 'params' keys
                  Example: {"function": func_ref, "params": {"arg1": val1}}
        
        Returns:
            Result of function execution
        """
        if not isinstance(item, dict):
            raise ValueError("Queue item must be a dictionary")
        
        if "function" not in item:
            raise ValueError("Queue item must contain 'function' key")
        
        func = item["function"]
        params = item.get("params", {})
        
        if not callable(func):
            raise TypeError("'function' must be callable")
        
        if not isinstance(params, dict):
            raise TypeError("'params' must be a dictionary")
        
        return func(**params)


# Backward compatibility alias
ThreadWorker = CacheWorker


class ProcessWorker:
    """Process-based worker that processes items from queue"""
    
    def __init__(self, worker_id: str):
        """
        Initialize process worker
        
        Args:
            worker_id: Unique identifier for worker
        """
        self.worker_id = worker_id
        self.process = None
        self.running = False
    
    def start(self) -> None:
        """Start the process worker"""
        self.running = True
        self.process = multiprocessing.Process(target=self._run, daemon=False)
        self.process.start()
    
    def stop(self) -> None:
        """Stop the process worker"""
        self.running = False
        if self.process:
            self.process.join()
    
    def _run(self) -> None:
        """Worker loop - continuously process items from queue"""
        while self.running:
            try:
                item = get_from_queue_process()
                result = self._execute_task(item)
                print(f"[ProcessWorker {self.worker_id}] Executed: {item.get('function', 'unknown')} -> {result}")
            except IndexError:
                # Queue is empty, continue
                continue
            except Exception as e:
                print(f"[ProcessWorker {self.worker_id}] Error: {str(e)}")
    
    @staticmethod
    def _execute_task(item: Dict) -> Any:
        """
        Execute task from queue item
        
        Args:
            item: Dictionary with 'function' and 'params' keys
                  Example: {"function": func_ref, "params": {"arg1": val1}}
        
        Returns:
            Result of function execution
        """
        if not isinstance(item, dict):
            raise ValueError("Queue item must be a dictionary")
        
        if "function" not in item:
            raise ValueError("Queue item must contain 'function' key")
        
        func = item["function"]
        params = item.get("params", {})
        
        if not callable(func):
            raise TypeError("'function' must be callable")
        
        if not isinstance(params, dict):
            raise TypeError("'params' must be a dictionary")
        
        return func(**params)

