"""
Customer request validate - handles validation of customer requests
"""
import json
from typing import Dict, Any, Tuple
from src.businessmodels.request_validations import validation_request_schema
from src.core.func.return_core_result import CoreResult
from src.core.io import read
from pathlib import Path

def validate_cust_init_request(request_data: Dict[str, Any]) -> Tuple[bool, CoreResult]:

    try:
        business = request_data.get("business")
        
        if not business:
            return False, CoreResult(error="Missing 'business' field in request")
        
        try:
            schema_path = validation_request_schema(business, "start")
        except (ValueError, FileNotFoundError) as e:
            return False, CoreResult(error=str(e))

        path = Path(schema_path)
        
        result = read(path.name, path.parent)

        if result['status'] != 'success':
            raise Exception(result['error'])

        schema = result['data']['content']
        
        # Validate payload against schema
        is_valid, err_msg = _validate_customer_payload(request_data, schema)
        
        if is_valid:
            return True, CoreResult(data={
                "business": business,
                "state": "state",
                "message": "Customer request validation successful"
            })
        else:
            return False, CoreResult(error=f"Customer payload does not match c_request_init schema due to {err_msg}")
    
    except Exception as e:
        return False, CoreResult(error=f"Customer validation error: {str(e)}")


def _validate_customer_payload(payload: Dict[str, Any], schema: Dict[str, Any]) -> bool:
    """
    Validate customer payload against schema structure
    
    Args:
        payload: Request payload to validate
        schema: Schema definition
    
    Returns:
        True if valid, False otherwise
    """
    try:
        # Get the schema definition (assuming it's under a key like "customer")
        schema_def = schema.get("customer", {})
        missing_fields = []
        
        # Check required fields
        for field_name, field_schema in schema_def.items():
            if field_schema.get("required", True):
                if field_name not in payload:
                    missing_fields.append(field_name)

        if missing_fields:
            raise Exception(f'fields missing : {missing_fields}')
        
        return True, None
    except Exception as e :
        return False, str(e)
