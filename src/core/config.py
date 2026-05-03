from src.core.common import (CACHE_LOCK_ENABLED, PROCESS_LOCK_ENABLED, CACHE_LOCK_TIMEOUT, PROCESS_LOCK_TIMEOUT, CACHE_QUEUE_TIMEOUT, PROCESS_QUEUE_TIMEOUT, SERVER_IP, SERVER_PORT, SERVER_RELOAD, SERVER_WORKERS)
from src.core.manage_admin_data import read_xml
from src.core.common import ADMIN_DIR

class Config:
    def __init__(self):
        self._load_defaults()
        self._load_system_xml_overrides()
        self._load_server_config_overrides()
    
    def _load_defaults(self):
        self.cache_lock_enabled = CACHE_LOCK_ENABLED
        self.process_lock_enabled = PROCESS_LOCK_ENABLED
        self.cache_lock_timeout = CACHE_LOCK_TIMEOUT
        self.process_lock_timeout = PROCESS_LOCK_TIMEOUT
        self.cache_queue_timeout = CACHE_QUEUE_TIMEOUT
        self.process_queue_timeout = PROCESS_QUEUE_TIMEOUT
        self.thread_lock_enabled = self.cache_lock_enabled
        self.thread_lock_timeout = self.cache_lock_timeout
        self.thread_queue_timeout = self.cache_queue_timeout
        self.server_ip = SERVER_IP
        self.server_port = SERVER_PORT
        self.server_reload = SERVER_RELOAD
        self.server_workers = SERVER_WORKERS
    
    def _load_system_xml_overrides(self):
        try:
            result = read_xml("system.xml", str(ADMIN_DIR))
            if result["status"] != "success":
                return
            xml_data = result["data"]["content"]
            if isinstance(xml_data, dict) and "mandatory" in xml_data:
                mandatory = xml_data["mandatory"]
                cache_lock_config = mandatory.get("cache_lock") or mandatory.get("thread_lock")
                if cache_lock_config and isinstance(cache_lock_config, dict):
                    if "set" in cache_lock_config:
                        self.cache_lock_enabled = self._parse_bool(cache_lock_config["set"])
                        self.thread_lock_enabled = self.cache_lock_enabled
                    if "timeout" in cache_lock_config:
                        self.cache_lock_timeout = self._parse_int(cache_lock_config["timeout"])
                        self.thread_lock_timeout = self.cache_lock_timeout
                if "process_lock" in mandatory:
                    process_lock = mandatory["process_lock"]
                    if isinstance(process_lock, dict):
                        if "set" in process_lock:
                            self.process_lock_enabled = self._parse_bool(process_lock["set"])
                        if "timeout" in process_lock:
                            self.process_lock_timeout = self._parse_int(process_lock["timeout"])
                cache_queue_config = mandatory.get("cache_queue") or mandatory.get("thread_queue")
                if cache_queue_config and isinstance(cache_queue_config, dict) and "timeout" in cache_queue_config:
                    self.cache_queue_timeout = self._parse_int(cache_queue_config["timeout"])
                    self.thread_queue_timeout = self.cache_queue_timeout
                if "process_queue" in mandatory:
                    process_queue = mandatory["process_queue"]
                    if isinstance(process_queue, dict) and "timeout" in process_queue:
                        self.process_queue_timeout = self._parse_int(process_queue["timeout"])
        except:
            pass
    
    def _load_server_config_overrides(self):
        try:
            result = read_xml("server_config.xml", str(ADMIN_DIR))
            if result["status"] != "success":
                return
            xml_data = result["data"]["content"]
            if isinstance(xml_data, dict) and "server" in xml_data:
                server = xml_data["server"]
                if "host" in server:
                    host = server["host"]
                    if isinstance(host, dict):
                        if "ip" in host:
                            self.server_ip = str(host["ip"])
                        if "port" in host:
                            self.server_port = self._parse_int(host["port"])
                if "settings" in server:
                    settings = server["settings"]
                    if isinstance(settings, dict):
                        if "reload" in settings:
                            self.server_reload = self._parse_bool(settings["reload"])
                        if "workers" in settings:
                            self.server_workers = self._parse_int(settings["workers"])
        except:
            pass
    
    @staticmethod
    def _parse_bool(value) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ("true", "1", "yes")
        return bool(value)
    
    @staticmethod
    def _parse_int(value) -> int:
        try:
            return int(value)
        except:
            return 60
    
    def to_dict(self) -> dict:
        return {
            "cache_lock_enabled": self.cache_lock_enabled,
            "process_lock_enabled": self.process_lock_enabled,
            "cache_lock_timeout": self.cache_lock_timeout,
            "process_lock_timeout": self.process_lock_timeout,
            "cache_queue_timeout": self.cache_queue_timeout,
            "process_queue_timeout": self.process_queue_timeout,
            "server_ip": self.server_ip,
            "server_port": self.server_port,
            "server_reload": self.server_reload,
            "server_workers": self.server_workers
        }

config = Config()
