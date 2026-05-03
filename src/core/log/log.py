"""
Logging module - centralized logging with info, warning, and error levels
"""
import logging
import os
from datetime import datetime
from typing import Optional
from pathlib import Path


class Logger:
    """Centralized logger with formatted output"""
    
    def __init__(self, name: str = "core"):
        """
        Initialize logger
        
        Args:
            name: Logger name (default: "core")
        """
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Create console handler with formatting
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def initialize_file_logging(self, log_dir: str = "logs") -> None:
        """
        Initialize file logging
        
        Args:
            log_dir: Directory to store log files (default: "logs")
        """
        try:
            # Create logs directory if it doesn't exist
            Path(log_dir).mkdir(parents=True, exist_ok=True)
            
            # Create file handler
            log_file = os.path.join(log_dir, f"server_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            
            # Create formatter
            formatter = logging.Formatter(
                '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            
            # Add file handler to logger
            self.logger.addHandler(file_handler)
            self.info(f"File logging initialized", {"log_file": log_file})
        except Exception as e:
            self.error(f"Failed to initialize file logging", {"error": str(e)})
    
    def info(self, message: str, context: Optional[dict] = None) -> None:
        """
        Log info message
        
        Args:
            message: Log message
            context: Optional context dictionary
        """
        msg = self._format_message(message, context)
        self.logger.info(msg)
    
    def warning(self, message: str, context: Optional[dict] = None) -> None:
        """
        Log warning message
        
        Args:
            message: Log message
            context: Optional context dictionary
        """
        msg = self._format_message(message, context)
        self.logger.warning(msg)
    
    def error(self, message: str, context: Optional[dict] = None) -> None:
        """
        Log error message
        
        Args:
            message: Log message
            context: Optional context dictionary
        """
        msg = self._format_message(message, context)
        self.logger.error(msg)
    
    def debug(self, message: str, context: Optional[dict] = None) -> None:
        """
        Log debug message
        
        Args:
            message: Log message
            context: Optional context dictionary
        """
        msg = self._format_message(message, context)
        self.logger.debug(msg)
    
    @staticmethod
    def _format_message(message: str, context: Optional[dict] = None) -> str:
        """
        Format log message with optional context
        
        Args:
            message: Base message
            context: Optional context dictionary
        
        Returns:
            Formatted message
        """
        if context:
            context_str = " | ".join([f"{k}={v}" for k, v in context.items()])
            return f"{message} | {context_str}"
        return message


# Global logger instance
logger = Logger("core")


# Convenience functions
def info(message: str, context: Optional[dict] = None) -> None:
    """Log info message"""
    logger.info(message, context)


def warning(message: str, context: Optional[dict] = None) -> None:
    """Log warning message"""
    logger.warning(message, context)


def error(message: str, context: Optional[dict] = None) -> None:
    """Log error message"""
    logger.error(message, context)


def debug(message: str, context: Optional[dict] = None) -> None:
    """Log debug message"""
    logger.debug(message, context)
