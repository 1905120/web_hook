"""
Validate request - routes requests to appropriate validation functions
"""
from typing import Dict, Any, Tuple
from src.core.func.return_core_result import CoreResult

def validate_request(request_type: str, request_data: Dict[str, Any]) -> Tuple[bool, CoreResult]:
    """
    Route request to appropriate validation function based on request_type
    
    Args:
        request_type: Type of request validation needed (e.g., "c_request_init")
        request_data: Request JSON data containing business and payload
    
    Returns:
        Tuple of (is_valid: bool, result: CoreResult)
    """
    try:
        if request_type == "start":
            from src.core.session.validate.customer_request_validate import validate_cust_init_request
            return validate_cust_init_request(request_data)
        else:
            return False, CoreResult(error=f"Unknown request type: {request_type}")
    
    except Exception as e:
        return False, CoreResult(error=f"Request routing error: {str(e)}")
