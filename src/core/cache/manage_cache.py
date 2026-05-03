from src.core.lock import threadlock, processlock
from src.core.cache.shared_memory import shared_memory
from functools import wraps

def get() -> dict:
    return shared_memory.get()

def set(data: dict) -> None:
    shared_memory.set(data)

@threadlock
def lock_thread_and_get(key:str = 'ALL') -> dict:
    if key == 'ALL':
        return shared_memory.get()
    else:
        return shared_memory.get().get(key, {})

@processlock
def lock_process_and_get(key:str = 'ALL') -> dict:
    if key == 'ALL':
        return shared_memory.get()
    else:
        return shared_memory.get().get(key, {})

@threadlock
def lock_thread_and_set(data: dict) -> None:
    shared_memory.set(data)

@processlock
def lock_thread_and_set(data: dict) -> None:
    shared_memory.set(data)

def lock_and_get(key:str = 'ALL', lock:['thread', 'process']='thread') -> dict:
    if lock == 'thread':
        return lock_thread_and_get(key)
    elif lock == 'process':
        return lock_process_and_get(key)
    else:
        raise ValueError("Invalid lock type. Use 'thread' or 'process'.")   
    return lock_and_get(key)

def lock_and_set(data: dict, lock: ['thread', 'process'] = 'thread') -> None:
    if lock == 'thread':
        return lock_thread_and_set(data)
    elif lock == 'process':
        return lock_process_and_set(data)
    else:
        raise ValueError("Invalid lock type. Use 'thread' or 'process'.")   
    return lock_and_get(key)


