"""
Salon request validations - handles validation of salon business requests
"""
from dataclasses import dataclass
from pathlib import Path
from src.core.common import SRC_DIR


@dataclass
class SalonRequestValidations:
    
    start: Path = SRC_DIR / "business" / "salon" / "datamodel" / "customer" / "customer_schema.json"


def validation_request_schema(business: str, state: str) -> Path:

    validation_schemas = {
        "salon": {
            "start": SRC_DIR / "business" / "salon" / "datamodel" / "customer" / "customer_schema.json"
        }
    }
    
    if business not in validation_schemas:
        raise ValueError(f"Unsupported business type: {business}")
    
    if request_type not in validation_schemas[business]:
        raise ValueError(f"Unsupported request type '{request_type}' for business '{business}'")
    
    schema_path = validation_schemas[business][state]
    
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")
    
    return schema_path