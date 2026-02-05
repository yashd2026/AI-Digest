from telegram import Bot
from telegram.constants import ParseMode
from telegram.error import TelegramError
from src.services.config import settings
from src.services.logger import logger

TELEGRAM_MAX_LEN = 4096
CHUNK_SIZE = 4000


def _chunk(text: str) -> list[str]:
    if len(text) <= TELEGRAM_MAX_LEN:
        return [text] if text.strip() else []
    chunks = []
    while text:
        chunk = text[:CHUNK_SIZE]
        last_nl = chunk.rfind("\n")
        if last_nl > CHUNK_SIZE // 2:
            chunk = chunk[: last_nl + 1]
        chunks.append(chunk)
        text = text[len(chunk) :].lstrip()
    return chunks


async def send_telegram(message: str) -> str:
    if not (settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID):
        logger.error("Telegram not configured: set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
        return "failed"

    chat_id = str(settings.TELEGRAM_CHAT_ID).strip()
    try:
        bot = Bot(token=settings.TELEGRAM_BOT_TOKEN.strip())
        chunks = _chunk(message)
        if not chunks:
            logger.warning("Telegram message empty, nothing sent")
            return "sent"

        for i, chunk in enumerate(chunks):
            try:
                await bot.send_message(
                    chat_id=chat_id,
                    text=chunk,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True,
                )
            except TelegramError as e:
                err = str(e).lower()
                if "too long" in err or "parse" in err or "entities" in err:
                    logger.warning("Telegram HTML failed (%s), sending as plain text", e)
                    await bot.send_message(
                        chat_id=chat_id,
                        text=chunk,
                        disable_web_page_preview=True,
                    )
                else:
                    raise
            if len(chunks) > 1:
                logger.debug("Sent chunk %s/%s", i + 1, len(chunks))

        logger.info("Telegram message sent (%s chunk(s))", len(chunks))
        return "sent"

    except TelegramError as e:
        logger.error("Telegram API error: %s", e)
        return "failed"
    except Exception as e:
        logger.exception("Telegram delivery failed: %s", e)
        return "failed"
