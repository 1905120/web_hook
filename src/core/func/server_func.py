from src.core.manage_admin_data import read_xml
from src.core.manage_dir import create_dir
from src.core.common import ADMIN_DIR
from src.core.func.return_core_result import CoreResult
from src.core.cache.shared_memory import shared_memory
from src.core.cache.manage_cache import lock_and_get, lock_and_set
import threading

def get_logger():
    cache = lock_and_get()
    return cache.get("basic-log")

def initialize_dir():
    try:
        logger = get_logger()
        if logger:
            logger.info("Starting directory initialization")
        read_result = read_xml("paths.xml", str(ADMIN_DIR / "paths"))
        if read_result["status"] != "success":
            if logger:
                logger.error("Failed to read paths.xml", {"error": read_result['error'].get('error_msg')})
            return CoreResult(error=f"Failed to read paths.xml: {read_result['error'].get('error_msg', 'Unknown error')}").to_dict()
        paths_data = read_result["data"]["content"]
        created_paths, failed_paths = [], []
        if isinstance(paths_data, dict) and "mandatory" in paths_data:
            paths_dict = paths_data["mandatory"]
            if "paths" in paths_dict:
                paths_list = paths_dict["paths"]
                if isinstance(paths_list, dict) and "path" in paths_list:
                    path_items = paths_list["path"]
                    if isinstance(path_items, str):
                        path_items = [path_items]
                    elif not isinstance(path_items, list):
                        path_items = [path_items]
                    for path in path_items:
                        try:
                            create_result = create_dir(path)
                            if create_result["status"] == "success":
                                created_paths.append(create_result["data"]["path"])
                                if logger:
                                    logger.debug(f"Directory created: {path}")
                            else:
                                failed_paths.append({"path": path, "error": create_result["error"].get("error_msg", "Unknown error")})
                                if logger:
                                    logger.warning(f"Failed to create directory: {path}", {"error": create_result["error"].get("error_msg")})
                        except Exception as e:
                            failed_paths.append({"path": path, "error": str(e)})
                            if logger:
                                logger.error(f"Exception creating directory: {path}", {"error": str(e)})
        status = "partial" if failed_paths else "success"
        error_msg = f"Failed to create {len(failed_paths)} directories" if failed_paths else None
        if logger:
            logger.info(f"Directory initialization complete", {"created": len(created_paths), "failed": len(failed_paths)})
        return CoreResult(data={"created_paths": created_paths, "failed_paths": failed_paths, "total_created": len(created_paths), "total_failed": len(failed_paths)}, error=error_msg, status=status).to_dict()
    except Exception as e:
        logger = get_logger()
        if logger:
            logger.error("Directory initialization failed", {"error": str(e)})
        return CoreResult(error=str(e)).to_dict()

def initialize_cache():
    try:
        logger = get_logger()
        if logger:
            logger.info("Starting cache initialization")
        read_result = read_xml("variables.xml", str(ADMIN_DIR))
        if read_result["status"] != "success":
            if logger:
                logger.warning("variables.xml not found, initializing empty cache")
            lock_and_set({})
            return CoreResult(data={"cache_initialized": True, "variables_loaded": 0}).to_dict()
        xml_data = read_result["data"]["content"]
        cache_data = {}
        if isinstance(xml_data, dict) and "variables" in xml_data:
            variables = xml_data["variables"]
            if isinstance(variables, dict):
                cache_data = variables
        lock_and_set(cache_data)
        if logger:
            logger.info(f"Cache initialization complete", {"variables_loaded": len(cache_data)})
        return CoreResult(data={"cache_initialized": True, "variables_loaded": len(cache_data)}).to_dict()
    except Exception as e:
        logger = get_logger()
        if logger:
            logger.error("Cache initialization failed", {"error": str(e)})
        return CoreResult(error=str(e)).to_dict()

def _start_workers_in_parallel(num_workers: int, logger):
    from src.core.workers.worker import CacheWorker
    try:
        worker_threads = []
        for i in range(num_workers):
            worker_id = f"worker_{i+1}"
            worker = CacheWorker(worker_id)
            # worker_thread = threading.Thread(target=_run_worker_loop, args=(worker, logger), daemon=False, name=worker_id)
            worker.start()
            worker_threads.append(worker.thread)
            logger.info(f"Worker thread started", {"worker_id": worker_id})
        logger.info(f"All {num_workers} worker threads initialized and running")
        cache = lock_and_get()
        if "workers" not in cache:
            cache["workers"] = {}
        cache["workers"]["threads"] = worker_threads
        cache["workers"]["count"] = num_workers
        lock_and_set(cache)
    except Exception as e:
        logger.error("Failed to start worker threads", {"error": str(e)})

def _run_worker_loop(worker, logger):
    try:
        from src.core.queue.manage_queue import get_from_queue_cache
        logger.info(f"Worker loop started", {"worker_id": worker.worker_id})
        # worker.start()
        while True:
            try:
                task = get_from_queue_cache()
                if task:
                    func = task.get("function")
                    params = task.get("params", {})
                    try:
                        result = func(**params)
                        logger.debug(f"Task executed successfully", {"worker_id": worker.worker_id, "function": func.__name__ if hasattr(func, '__name__') else str(func)})
                    except Exception as e:
                        logger.error(f"Task execution failed", {"worker_id": worker.worker_id, "error": str(e)})
            except IndexError:
                import time
                time.sleep(0.1)
            except Exception as e:
                logger.error(f"Worker loop error", {"worker_id": worker.worker_id, "error": str(e)})
    except Exception as e:
        logger.error(f"Worker initialization failed", {"error": str(e)})

def server_start(app):
    try:
        from src.core.server_cache.cache_init import initialize_cache_with_schema
        cache_data = initialize_cache_with_schema()
        lock_and_set(cache_data)
        from src.core.log.log import logger
        logger.initialize_file_logging("logs")
        cache_data = lock_and_get()
        cache_data["basic-log"] = logger
        lock_and_set(cache_data)
        logger.info("Starting server initialization sequence")
        logger.info("Cache initialized with schema defaults")
        logger.info("Initializing directories")
        dir_result = initialize_dir()
        if dir_result["status"] == "error":
            logger.error("Directory initialization failed", {"error": dir_result['error'].get('error_msg')})
            return CoreResult(error=f"Directory initialization failed: {dir_result['error'].get('error_msg')}").to_dict()
        logger.info(f"Directories initialized", {"created": dir_result['data']['total_created']})
        from src.core.config import config
        logger.info("Loading server configuration")
        server_ip = config.server_ip
        server_port = config.server_port
        server_reload = config.server_reload
        server_workers = config.server_workers
        cache_data = lock_and_get()
        system_config = {"server-ip": server_ip, "server-port": server_port, "server-reload": server_reload, "server-workers": server_workers}
        cache_data["system-config"] = system_config
        lock_and_set(cache_data)
        logger.info(f"Server configuration loaded and cached", {"ip": server_ip, "port": server_port, "reload": server_reload, "workers": server_workers})
        logger.info("Retrieving server configuration from cache")
        cache_data = lock_and_get()
        system_config = cache_data.get("system-config", {})
        cached_ip = system_config.get("server-ip", server_ip)
        cached_port = system_config.get("server-port", server_port)
        cached_reload = system_config.get("server-reload", server_reload)
        cached_workers = system_config.get("server-workers", server_workers)
        logger.info(f"Starting FastAPI server", {"host": cached_ip, "port": cached_port, "reload": cached_reload, "workers": cached_workers})
        logger.info("Initializing workers in parallel threads")
        _start_workers_in_parallel(cached_workers, logger)
        logger.info("Starting server with Waitress")
        from waitress import serve
        serve(app, host=cached_ip, port=cached_port, threads=cached_workers)
        return CoreResult(data={"server_started": True, "host": cached_ip, "port": cached_port, "reload": cached_reload, "workers": cached_workers}).to_dict()
    except Exception as e:
        logger = get_logger()
        if logger:
            logger.error("Server startup failed", {"error": str(e)})
        return CoreResult(error=f"Server startup failed: {str(e)}").to_dict()
