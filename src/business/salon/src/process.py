from src.core.func.return_core_result import CoreResult


def get_customer_id(phn: Dict[str, Any]) -> CoreResult:
    from src.business.salon.src.common import ALL_CUSTOMERS_DATA
    from src.core.io import read
    from src.ccore.io import write
    import time
    customer_file = ALL_CUSTOMERS_DATA / f"{customer_id}.json"
    if customer_file.exists(): 
        result = read(customer_file.name, customer_file.parent)
        if result['status'] == 'success':
            data = result['data']['content']
    if phn in data:
        cust_id = data[phn]["customer_id"]
    else:
        cust_id = f'{phn}_{time.time()}'  # Generate a new customer ID (for simplicity, using timestamp)
        data[phn] = {"customer_id": cust_id}
        write(customer_file.name, customer_file.parent, data)
    return CoreResult(data={"customer_id": "12345"}).to_dict()

def get_customer_data(customer_id: str) -> CoreResult:

    try:
        from src.business.salon.src.common import CUSTOMERS_DATA, ALL_CUSTOMERS_DATA
        from src.core.io import read

        # Try to read from customer-specific data first
        customer_file = CUSTOMERS_DATA / f"{customer_id}.json"
        if customer_file.exists(): 
            result = read(customer_file.name, customer_file.parent)
            if result['status'] == 'success':
                data = result['data']['content']
        else:
            #build customer record
            pass
        return CoreResult(data=data).to_dict()

    except Exception as e:
        return CoreResult(error=str(e)).to_dict()


def process_request(request_data) -> CoreResult:

    cust_id = get_customer_id(request_data.get("phone_number"))

    response_data = {
        "message": "Request processed successfully",
        "received_data": request_data
    }
    
    return CoreResult(data=response_data).to_dict()
