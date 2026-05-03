import os
from typing import Any, Literal
from src.core.lock import threadlock, processlock
from src.core.handle_data.data_in import read_local
from src.core.handle_data.data_out import write_local
from src.core.func.return_core_result import CoreResult


def write(
    filename: str,
    path: str,
    data: Any,
    lock_type: Literal["cache", "process"] = "cache",
    storage_type: Literal["local", "db"] = "local",
):
    """
    Write data to a file with optional locking (Public API).
    File type (JSON or text) is determined by extension.
    
    Args:
        filename: Name of the file to write (.json for JSON, .txt for text)
        path: Directory path where file will be saved
        data: Data to write (dict/list for JSON, string for text)
        lock_type: "cache" for cache lock, "process" for process lock
        storage_type: "local" for local directory, "db" for database
    
    Returns:
        CoreResult with file path
    """
    try:
        def _write_operation():
            if storage_type == "local":
                return write_local(filename, path, data)
            else:
                # Placeholder for database write logic
                file_path = os.path.join(path, filename)
                print(f"[DB] Writing to database: {file_path}")
                return file_path
        
        # Apply appropriate lock decorator
        if lock_type == "cache":
            write_func = threadlock(_write_operation)
        else:  # process
            write_func = processlock(_write_operation)
        
        file_path = write_func()
        return CoreResult(data={"file_path": file_path}).to_dict()
    except Exception as e:
        return CoreResult(error=str(e)).to_dict()


def read(
    filename: str,
    path: str,
    lock_type: Literal["cache", "process"] = "cache",
    storage_type: Literal["local", "db"] = "local",
):
    """
    Read data from a file with optional locking (Public API).
    File type (JSON or text) is determined by extension.
    
    Args:
        filename: Name of the file to read (.json for JSON, .txt for text)
        path: Directory path where file is located
        lock_type: "cache" for cache lock, "process" for process lock
        storage_type: "local" for local directory, "db" for database
    
    Returns:
        CoreResult with data and file_path
    """
    try:
        def _read_operation():
            if storage_type == "local":
                return read_local(filename, path)
            else:
                # Placeholder for database read logic
                file_path = os.path.join(path, filename)
                print(f"[DB] Reading from database: {file_path}")
                return {}, file_path
        
        # Apply appropriate lock decorator
        if lock_type == "cache":
            read_func = threadlock(_read_operation)
        else:  # process
            read_func = processlock(_read_operation)
        
        data, file_path = read_func()
        return CoreResult(data={
            "content": data,
            "file_path": file_path
        }).to_dict()
    except Exception as e:
        return CoreResult(error=str(e)).to_dict()


# Internal functions (no CoreResult wrapper)
def _write_internal(
    filename: str,
    path: str,
    data: Any,
    lock_type: Literal["cache", "process"] = "cache",
    storage_type: Literal["local", "db"] = "local",
) -> str:
    """
    Internal write function - returns raw file path
    """
    def _write_operation():
        if storage_type == "local":
            return write_local(filename, path, data)
        else:
            file_path = os.path.join(path, filename)
            return file_path
    
    if lock_type == "cache":
        write_func = threadlock(_write_operation)
    else:
        write_func = processlock(_write_operation)
    
    return write_func()


def _read_internal(
    filename: str,
    path: str,
    lock_type: Literal["cache", "process"] = "cache",
    storage_type: Literal["local", "db"] = "local",
) -> tuple[Any, str]:
    """
    Internal read function - returns raw tuple (data, file_path)
    """
    def _read_operation():
        if storage_type == "local":
            return read_local(filename, path)
        else:
            file_path = os.path.join(path, filename)
            return {}, file_path
    
    if lock_type == "cache":
        read_func = threadlock(_read_operation)
    else:
        read_func = processlock(_read_operation)
    
    return read_func()

