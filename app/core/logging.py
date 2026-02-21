import logging
import sys
from pydantic import BaseModel

class LogConfig(BaseModel):
    level: str = "DEBUG"
    format: str = "%(asctime)s [%(levelname)-8s] %(name)s: %(message)s"

def setup_logging(config: LogConfig = LogConfig()) -> None:
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    logging.basicConfig(
        level=getattr(logging, config.level.upper()),
        format=config.format,
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True
    )

logger = logging.getLogger("invoice_system")
log_debug = logger.debug
log_info = logger.info
log_warning = logger.warning
log_error = logger.error
log_critical = logger.critical
