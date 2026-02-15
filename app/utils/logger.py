"""
Logging Configuration
Beautiful console logging with Rich
"""

import logging
from rich.logging import RichHandler
from rich.console import Console
from pathlib import Path
from config.settings import settings

console = Console()

def setup_logger(name: str) -> logging.Logger:
    """Setup logger with Rich formatting"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    
    # Console handler
    console_handler = RichHandler(
        rich_tracebacks=True,
        markup=True,
        show_time=True,
        show_path=False
    )
    console_handler.setLevel(logging.INFO)
    logger.addHandler(console_handler)
    
    # File handler
    log_file = Path(settings.logs_path) / "agent.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_handler.setFormatter(file_format)
    logger.addHandler(file_handler)
    
    return logger