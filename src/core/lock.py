import threading
import multiprocessing
from functools import wraps
from typing import Callable, Any

_cache_lock = threading.Lock()
_process_lock = multiprocessing.Lock()

def threadlock(func: Callable, timeout: float = None) -> Callable:
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        from src.core.common import CACHE_LOCK_TIMEOUT
        actual_timeout = timeout if timeout is not None else CACHE_LOCK_TIMEOUT
        acquired = _cache_lock.acquire(timeout=actual_timeout)
        if not acquired:
            raise TimeoutError(f"Failed to acquire cache lock within {actual_timeout} seconds")
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            _cache_lock.release()
    return wrapper

def processlock(func: Callable, timeout: float = None) -> Callable:
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        from src.core.common import PROCESS_LOCK_TIMEOUT
        actual_timeout = timeout if timeout is not None else PROCESS_LOCK_TIMEOUT
        acquired = _process_lock.acquire(timeout=actual_timeout)
        if not acquired:
            raise TimeoutError(f"Failed to acquire process lock within {actual_timeout} seconds")
        try:
            return func(*args, **kwargs)
        finally:
            _process_lock.release()
    return wrapper
