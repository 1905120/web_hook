"""
Manage directories - create and delete with permission handling
"""
import os
import stat
import shutil
from src.core.func.return_core_result import CoreResult


def create_dir(path: str):
    """
    Create a directory with permission handling
    
    Args:
        path: Directory path to create
    
    Returns:
        CoreResult with directory path
    """
    try:
        # Try to create directory normally
        os.makedirs(path, exist_ok=True)
        return CoreResult(data={
            "path": path,
            "created": True
        }).to_dict()
    except PermissionError:
        # If permission denied, try to change parent directory permissions
        parent_dir = os.path.dirname(path)
        if parent_dir and os.path.exists(parent_dir):
            try:
                # Change parent directory permissions to allow creation
                os.chmod(parent_dir, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
                os.makedirs(path, exist_ok=True)
                return CoreResult(data={
                    "path": path,
                    "created": True,
                    "permissions_changed": True
                }).to_dict()
            except Exception as e:
                return CoreResult(error=f"Failed to create directory {path}: {str(e)}").to_dict()
        else:
            return CoreResult(error=f"Cannot create directory {path}: parent directory not accessible").to_dict()


def delete_dir(path: str):
    """
    Delete a directory with permission handling
    
    Args:
        path: Directory path to delete
    
    Returns:
        CoreResult with deletion status
    """
    if not os.path.exists(path):
        return CoreResult(error=f"Directory does not exist: {path}").to_dict()
    
    try:
        # Try to delete directory normally
        shutil.rmtree(path)
        return CoreResult(data={
            "path": path,
            "deleted": True
        }).to_dict()
    except PermissionError:
        # If permission denied, change permissions and retry
        try:
            # Change directory permissions recursively
            for root, dirs, files in os.walk(path, topdown=False):
                for dir_name in dirs:
                    dir_path = os.path.join(root, dir_name)
                    os.chmod(dir_path, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
                for file_name in files:
                    file_path = os.path.join(root, file_name)
                    os.chmod(file_path, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
                os.chmod(root, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
            
            # Try to delete again
            shutil.rmtree(path)
            return CoreResult(data={
                "path": path,
                "deleted": True,
                "permissions_changed": True
            }).to_dict()
        except Exception as e:
            return CoreResult(error=f"Failed to delete directory {path}: {str(e)}").to_dict()

