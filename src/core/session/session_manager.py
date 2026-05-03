from typing import Dict, Any, Callable, Optional
import time
import uuid
from src.core.common import SYNC_BLOCK, ASYNC_POLL
from src.core.func.return_core_result import CoreResult
from src.core.queue.manage_queue import add_to_queue_cache
from src.core.cache.manage_cache import lock_and_get
from src.core.cache.shared_memory import shared_memory

def session_process(session_id: str, params: Dict[str, Any], function: Callable, cache_key: str, request_type: str, timeout: float = 30.0) -> CoreResult:
    try:
        if request_type == SYNC_BLOCK:
            return _process_sync_block(params, function, cache_key, session_id, timeout)
        elif request_type == ASYNC_POLL:
            return _process_async_poll(params, function, cache_key, session_id)
        else:
            return CoreResult(error=f"Unknown request type: {request_type}")
    except Exception as e:
        return CoreResult(error=f"Session processing error: {str(e)}")

def _process_sync_block(params: Dict[str, Any], function: Callable, cache_key: str, session_id: str = None, timeout: float = 30.0) -> CoreResult:
    try:
        return process_request_with_queue(function=function, session_id=session_id or cache_key, params=params, timeout=timeout)
    except Exception as e:
        return CoreResult(error=f"Sync block processing error: {str(e)}")

def _process_async_poll(params: Dict[str, Any], function: Callable, cache_key: str, session_id: str = None) -> CoreResult:
    try:
        request = RequestData(function, session_id or cache_key, params)
        request_key = f"request_{request.request_id}"
        update_key_cache(request_key, {
            "request_id": request.request_id,
            "session_id": session_id or cache_key,
            "status": "pending",
            "created_at": time.time()
        })
        add_to_queue_cache(function, params)
        return CoreResult(data={
            "request_id": request.request_id,
            "session_id": session_id or cache_key,
            "cache_key": cache_key,
            "request_type": "ASYNC-POLL",
            "status": "pending",
            "message": "Request queued for async processing. Use request_id to poll for result."
        })
    except Exception as e:
        return CoreResult(error=f"Async poll processing error: {str(e)}")

class RequestData:
    def __init__(self, function: Callable, session_id: str, params: Dict[str, Any] = None):
        self.request_id = str(uuid.uuid4())
        self.function = function
        self.session_id = session_id
        self.params = params or {}
        self.status = "pending"
        self.result = None
        self.error = None

def process_request_with_queue(function: Callable, session_id: str, params: Dict[str, Any] = None, timeout: float = 30.0) -> CoreResult:
    try:
        request = RequestData(function, session_id, params)
        request_key = f"request_{request.request_id}"
        add_to_queue_cache(function, params)
        result = _wait_for_result(request_key, timeout)
        if result.get("error"):
            return CoreResult(error=result["error"])
        return CoreResult(data={
            "request_id": request.request_id,
            "session_id": session_id,
            "status": "completed",
            "result": result.get("result")
        })
    except Exception as e:
        return CoreResult(error=f"Request processing error: {str(e)}")

def _wait_for_result(request_key: str, timeout: float) -> Dict[str, Any]:
    start_time = time.time()
    poll_interval = 0.1
    while time.time() - start_time < timeout:
        try:
            cache = lock_and_get()
            request_data = cache.get(request_key)
            if request_data and request_data.get("status") == "completed":
                delete_key_cache(request_key)
                return {"result": request_data.get("result"), "error": request_data.get("error")}
            time.sleep(poll_interval)
        except Exception as e:
            return {"error": f"Error waiting for result: {str(e)}"}
    delete_key_cache(request_key)
    return {"error": f"Request timeout after {timeout} seconds"}

def update_request_status(request_id: str, status: str, result: Any = None, error: str = None) -> None:
    request_key = f"request_{request_id}"
    update_key_cache(request_key, {
        "status": status,
        "result": result,
        "error": error,
        "completed_at": time.time()
    })

def poll_request_result(request_id: str) -> CoreResult:
    try:
        request_key = f"request_{request_id}"
        cache = lock_and_get()
        request_data = cache.get(request_key)
        if not request_data:
            return CoreResult(error=f"Request {request_id} not found")
        status = request_data.get("status")
        if status == "completed":
            delete_key_cache(request_key)
            if request_data.get("error"):
                return CoreResult(error=request_data.get("error"))
            return CoreResult(data={"request_id": request_id, "status": "completed", "result": request_data.get("result")})
        elif status == "pending":
            return CoreResult(data={"request_id": request_id, "status": "pending", "message": "Request is still processing"})
        else:
            return CoreResult(data={"request_id": request_id, "status": status, "message": f"Request status: {status}"})
    except Exception as e:
        return CoreResult(error=f"Error polling request: {str(e)}")
