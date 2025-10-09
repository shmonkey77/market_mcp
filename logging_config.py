"""
Centralized logging configuration for the Market Analysis MCP system.
Provides consistent, colorful, and informative logging across all components.
"""

import logging
import sys
from typing import Optional
from datetime import datetime
import os


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for different log levels."""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    # Emoji prefixes for different components
    COMPONENT_EMOJIS = {
        'mcp': '🔧',
        'agent': '🤖',
        'api': '🌐',
        'client': '📡',
        'service': '⚙️',
        'specialist': '👨‍💼',
        'tools': '🛠️',
        'discovery': '🔍',
        'demographic': '👥',
        'employment': '💼',
        'business': '🏢',
        'census': '📊',
        'bls': '📈',
        'cbp': '🏭',
        'datagov': '🗃️'
    }
    
    def format(self, record):
        # Get component emoji based on logger name
        component_emoji = self._get_component_emoji(record.name)
        
        # Color the log level
        level_color = self.COLORS.get(record.levelname, '')
        reset_color = self.COLORS['RESET']
        
        # Format timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime('%H:%M:%S')
        
        # Create the formatted message
        formatted_msg = (
            f"{level_color}[{timestamp}] {component_emoji} "
            f"{record.levelname:<8}{reset_color} "
            f"{record.name}: {record.getMessage()}"
        )
        
        # Add exception info if present
        if record.exc_info:
            formatted_msg += f"\n{self.formatException(record.exc_info)}"
            
        return formatted_msg
    
    def _get_component_emoji(self, logger_name: str) -> str:
        """Get appropriate emoji for logger component."""
        name_lower = logger_name.lower()
        
        for component, emoji in self.COMPONENT_EMOJIS.items():
            if component in name_lower:
                return emoji
                
        return '📋'  # Default emoji


def setup_logging(
    level: str = "INFO",
    log_to_file: bool = False,
    log_file_path: Optional[str] = None,
    component: str = "system"
) -> logging.Logger:
    """
    Set up centralized logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to also log to a file
        log_file_path: Path to log file (if log_to_file is True)
        component: Component name for the logger
        
    Returns:
        Configured logger instance
    """
    
    # Convert string level to logging constant
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    
    # Create logger
    logger = logging.getLogger(component)
    logger.setLevel(numeric_level)
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(ColoredFormatter())
    logger.addHandler(console_handler)
    
    # File handler (optional)
    if log_to_file:
        if not log_file_path:
            log_file_path = f"logs/{component}_{datetime.now().strftime('%Y%m%d')}.log"
        
        # Create logs directory if it doesn't exist
        os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
        
        file_handler = logging.FileHandler(log_file_path)
        file_handler.setLevel(numeric_level)
        
        # Use a simpler format for file logging (no colors)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    # Prevent propagation to avoid duplicate logs
    logger.propagate = False
    
    return logger


def setup_mcp_logging(level: str = "INFO") -> logging.Logger:
    """Set up logging specifically for MCP server components."""
    return setup_logging(level=level, component="mcp")


def setup_agent_logging(level: str = "INFO") -> logging.Logger:
    """Set up logging specifically for Agent API components."""
    return setup_logging(level=level, component="agent")


def setup_client_logging(level: str = "INFO") -> logging.Logger:
    """Set up logging for client components."""
    return setup_logging(level=level, component="client")


def log_request_start(logger: logging.Logger, endpoint: str, params: dict = None):
    """Log the start of a request with consistent formatting."""
    params_str = f" with params: {params}" if params else ""
    logger.info(f"🚀 Starting request to {endpoint}{params_str}")


def log_request_success(logger: logging.Logger, endpoint: str, duration: float = None):
    """Log successful request completion."""
    duration_str = f" ({duration:.2f}s)" if duration else ""
    logger.info(f"✅ Request to {endpoint} completed successfully{duration_str}")


def log_request_error(logger: logging.Logger, endpoint: str, error: Exception, duration: float = None):
    """Log request errors with consistent formatting."""
    duration_str = f" after {duration:.2f}s" if duration else ""
    logger.error(f"❌ Request to {endpoint} failed{duration_str}: {error}")


def log_data_summary(logger: logging.Logger, data_type: str, count: int, location: str = None):
    """Log data retrieval summaries."""
    location_str = f" for {location}" if location else ""
    logger.info(f"📊 Retrieved {count} {data_type} records{location_str}")


def log_analysis_step(logger: logging.Logger, step: str, details: str = None):
    """Log analysis processing steps."""
    details_str = f": {details}" if details else ""
    logger.info(f"🔄 {step}{details_str}")


def log_server_startup(logger: logging.Logger, server_type: str, port: int, additional_info: str = None):
    """Log server startup with consistent formatting."""
    info_str = f" - {additional_info}" if additional_info else ""
    logger.info(f"🚀 {server_type} starting on port {port}{info_str}")


def log_server_ready(logger: logging.Logger, server_type: str, port: int):
    """Log when server is ready to accept requests."""
    logger.info(f"✅ {server_type} ready and accepting requests on port {port}")


def log_server_shutdown(logger: logging.Logger, server_type: str):
    """Log server shutdown."""
    logger.info(f"🛑 {server_type} shutting down...")


# Environment variable to control logging level
DEFAULT_LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Global logger instances (can be imported and used directly)
mcp_logger = setup_mcp_logging(DEFAULT_LOG_LEVEL)
agent_logger = setup_agent_logging(DEFAULT_LOG_LEVEL)
client_logger = setup_client_logging(DEFAULT_LOG_LEVEL)
