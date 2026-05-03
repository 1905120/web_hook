from typing import Dict, Any
import time
from src.core.func.return_core_result import CoreResult
from src.core.cache.manage_cache import lock_and_get, get, set
from src.core.lock import threadlock
from src.core.session.validate.validate_request import validate_request as validate_session_request
from src.core.session.load_session import load_session
from src.core.session.session_manager import session_process

logger = lock_and_get(key="basic-log")

@threadlock
def update_process_session(session_id: str, cache_key: str, session_data: Dict[str, Any]) -> CoreResult:
    try:
        cache = get()
        if "process-session" not in cache:
            cache["process-session"] = {}
            if cache_key not in cache["process-session"]:
                cache["process-session"][cache_key] = {}

        cache["process-session"][session_id] = {cache_key: session_data}
        set(cache)

    except Exception as e:
        logger.error("Error updating process session", {"error": str(e), "session_id": session_id, "cache_key": cache_key})


def manage_process_session(request_type: str, request_data: Dict[str, Any]) -> CoreResult:
    try:
        if request_type == "c_request_init":
            session_id = request_data.get("session_id") or request_data.get("id")
            cache_key = request_data.get("cache_key", "default")
            if not session_id:
                return CoreResult(error="session_id not found in request_data")

            session_info = {
                "function": request_data.get("function", "c_request_init"),
                "result_type": "direct",
                "result": {
                    "status": "initialized",
                    "created_at": time.time(),
                    "timestamp": time.time(),
                    "request_type": request_type,
                    "session_id": session_id
                }
            }

            update_process_session(session_id, cache_key, session_info)
            
            return CoreResult(data=session_info)

        else:
            session_id = request_data.get("session_id") or request_data.get("id")
            cache_key = request_data.get("cache_key", "default")
            if not session_id:
                return CoreResult(error="session_id not found in request_data")
            cache = lock_and_get()
            if "process-session" not in cache or session_id not in cache["process-session"]:
                return CoreResult(error=f"Session {session_id} not found in cache")
            session_container = cache["process-session"][session_id]
            if cache_key not in session_container:
                return CoreResult(error=f"Cache key '{cache_key}' not found for session {session_id}")
            session_info = session_container[cache_key]
            session_result = session_info.get("result", {})
            session_timestamp = session_result.get("timestamp")
            if not session_timestamp:
                return CoreResult(error="Session timestamp not found")
            current_time = time.time()
            session_age = current_time - session_timestamp
            timeout_threshold = 10 * 60
            if session_age > timeout_threshold:
                del cache["process-session"][session_id]
                lock_and_set(cache)
                return CoreResult(error=f"Session {session_id} has expired (age: {session_age:.0f}s, timeout: {timeout_threshold}s). Session removed from cache.")
            if request_type == "request_parse":
                return CoreResult(data={
                    "session_id": session_id,
                    "cache_key": cache_key,
                    "request_type": request_type,
                    "status": "parsed",
                    "session_age": session_age,
                    "message": "Request parsed successfully"
                })
            return CoreResult(data={
                "session_id": session_id,
                "cache_key": cache_key,
                "request_type": request_type,
                "status": "managed",
                "session_age": session_age,
                "message": f"Request type '{request_type}' managed successfully"
            })
    except Exception as e:
        return CoreResult(error=f"Session management error: {str(e)}")

def process_session(state: str, request_data: Dict[str, Any]) -> CoreResult:
    try:
        is_valid, validation_message = validate_session_request(request_type, request_data)
        if not is_valid:
            return CoreResult(error=validation_message)

        session_id, formatted_params, func, cache_key, sync_type = load_session(request_type, request_data)

        request_data['session_id'] = session_id
        request_data['cache_key'] = cache_key
        update_result = manage_process_session(request_type, request_data)
        if update_result.to_dict()['status'] != "success":
            return CoreResult(error=update_result.error)
        
        result = session_process(session_id, formatted_params, func, cache_key, sync_type)
        if not result.to_dict()['status'] != "success":
            return CoreResult(error=result.error)
        return CoreResult(data={"request_type": request_type, "status": "processed"})
    except Exception as e:
        return CoreResult(error=f"Session processing error: {str(e)}")

