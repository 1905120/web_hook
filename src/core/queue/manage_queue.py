from typing import Any, Callable, Dict
from src.core.queue.queue import queue
import threading
import multiprocessing
from src.core.common import REQUEST_QUEUE_TIMEOUT
from src.core.lock import threadlock

actual_timeout =  REQUEST_QUEUE_TIMEOUT

def add_to_queue_cache(func: Callable, params: Dict = None) -> None:
    if not callable(func):
        raise TypeError("func must be callable")
    if params is None:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params must be a dictionary")
    queue.add({"function": func, "params": params})

def get_from_queue_cache() -> Dict:
    from src.core.config import config
    return queue.get(timeout=config.cache_queue_timeout)

add_to_queue_thread = add_to_queue_cache
get_from_queue_thread = get_from_queue_cache

def add_to_queue_process(func: Callable, params: Dict = None) -> None:
    with _process_lock(timeout=actual_timeout):
        if not callable(func):
            raise TypeError("func must be callable")
        if params is None:
            params = {}
        if not isinstance(params, dict):
            raise TypeError("params must be a dictionary")
        queue.add({"function": func, "params": params})

def get_from_queue_process() -> Dict:
    with _process_lock(timeout=actual_timeout):
        from src.core.config import config
        return queue.get(timeout=config.process_queue_timeout)
