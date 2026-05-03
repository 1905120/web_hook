"""
Create params - handles creation and management of request parameters
"""
import json
from typing import Dict, Any
from pathlib import Path
from src.core.func.return_core_result import CoreResult
from src.businessmodels.request_validations import validation_request_schema
from src.core.io import read

def add_c_salon_request_init(request_data: Dict[str, Any]) -> CoreResult:
    """
    Create and format request parameters for salon customer initialization using schema definition
    
    Args:
        request_data: Raw request data containing customer information
    
    Returns:
        CoreResult with formatted parameters matching customer schema
    """
    # Get schema path for salon c_request_init
    schema_path = validation_request_schema("salon", "c_request_init")
    
    path = Path(schema_path)

    # Load schema
    result = read(path.name, path.parent)

    if result['status'] != 'success':
        raise Exception(result['error'])

    schema = result['data']['content']
    
    # Format data according to schema
    formatted_params = _format_data_by_schema(request_data, schema)
    
    return CoreResult(data=formatted_params)


def _format_data_by_schema(request_data: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format request data according to schema structure
    
    Args:
        request_data: Raw request data
        schema: Schema definition
    
    Returns:
        Formatted data matching schema structure
    """
    # Get the schema definition (e.g., "customer")
    schema_def = schema.get("customer", {})
    formatted_params = {}
    
    # Iterate through schema fields and build formatted data
    for field_name, field_schema in schema_def.items():
        field_type = field_schema.get("type")
        
        if field_type == "object" and field_name == "location":
            # Handle nested object (location)
            location_props = field_schema.get("properties", {})
            location_data = {}
            
            for prop_name, prop_schema in location_props.items():
                location_data[prop_name] = request_data.get(prop_name)
            
            formatted_params[field_name] = location_data
        else:
            # Handle simple fields
            formatted_params[field_name] = request_data.get(field_name)
    
    return formatted_params
