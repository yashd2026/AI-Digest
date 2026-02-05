import json
from datetime import date
from pathlib import Path
from src.services.telegram_client import send_telegram
from src.tools.telegram_message_builder import build_telegram_message
from src.services.logger import logger


async def deliver_telegram_digest():
    digest_file = sorted(Path("data").glob("digest_*.json"))[-1]
    digest = json.loads(digest_file.read_text(encoding="utf-8"))

    message = build_telegram_message(digest)

    # Save message to txt file
    today = date.today().isoformat()
    msg_file = Path("data") / f"telegram_message_{today}.txt"
    msg_file.write_text(message, encoding="utf-8")
    logger.info(f"  → Saved: {msg_file.name}")

    status = await send_telegram(message)
    logger.info(f"  → Telegram: {status}")
