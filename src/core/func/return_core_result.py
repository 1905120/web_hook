"""
Standardized result format for core functions
"""
from typing import Any, Optional, Dict, Literal


class CoreResult:
    """Standardized result format for all core functions"""
    
    def __init__(
        self,
        data: Any = None,
        error: Optional[str] = None,
        status: Literal["success", "error", "partial"] = None
    ):
        """
        Initialize CoreResult with raw data or error
        
        Args:
            data: Result data from function
            error: Error message if operation failed
            status: Explicit status - "success", "error", or "partial"
                   If not provided, auto-determined from data/error
        """
        self.data = data
        self.error = error
        self._explicit_status = status
    
    def to_dict(self) -> Dict:
        """
        Convert result to standardized dictionary format
        Uses explicit status if provided, otherwise auto-determines
        
        Returns:
            Dictionary with status, error, and data fields
        """
        # Determine status
        if self._explicit_status:
            status = self._explicit_status
        elif self.error:
            status = "error"
        else:
            status = "success"
        
        result = {
            "status": status,
            "error": {"error_msg": self.error} if self.error else {}
        }
        
        if self.data is not None:
            result["data"] = self.data
        
        return result
    
    def __repr__(self) -> str:
        return str(self.to_dict())
