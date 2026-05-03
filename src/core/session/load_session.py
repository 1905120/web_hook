"""
Load session - utility functions for loading session data
"""
from typing import Dict, Any, Callable, Tuple
from src.core.session.create_params import add_c_salon_request_init
from src.core.func.return_core_result import CoreResult
from src.core.cache_keys import CacheKeys
import uuid
from src.core.common import SYNC_BLOCK



def load_session(request_type, request_data: Dict[str, Any]) -> Tuple[Dict[str, Any], Callable, str]:
    """
    Load session data for customer request initialization
    
    Args:
        request_data: Request data containing business and payload
    
    Returns:
        Tuple of (formatted_params, function, cache_key)
    """

    cache_keys = CacheKeys()

    session_id = str(uuid.uuid4())

    if request_type == "c_request_init":
        from src.business.salon.src.process import process_request
        format_result = add_c_salon_request_init(request_data)
        formatted_params = format_result.data
        cache_key = cache_keys.LOGIN
        func = process_request
        sync_type = SYNC_BLOCK
        
    return session_id, formatted_params, func, cache_key, sync_type
