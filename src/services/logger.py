from loguru import logger
import sys
from .config import settings

logger.remove()

logger.add(
    sys.stdout,
    level=settings.LOG_LEVEL,
    format="<green>{time}</green> | <level>{level}</level> | {message}"
)

logger.add(
    "logs/app.log",
    level=settings.LOG_LEVEL,
    rotation="10 MB",
    retention="7 days",
    format="{time} | {level} | {message}"
)
