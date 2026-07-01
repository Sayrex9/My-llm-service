import hashlib
import logging
from typing import Optional
from cache.memory_cache import TTLCache
from llm.prompt_builder import build_prompt
from llm.client import llm_with_fallback
from config.settings import settings

logger = logging.getLogger(__name__)
cache: Optional[TTLCache] = None


def init_cache():
    global cache
    cache = TTLCache(settings.cache_ttl_seconds)


def make_cache_key(message: str, model: str, system_prompt: str) -> str:
    key_str = f"{message}|{model}|{system_prompt}"
    return hashlib.sha256(key_str.encode("utf-8")).hexdigest()


async def chat_pipeline(message: str) -> dict:
    logger.info("pipeline.start", extra={"message_len": len(message)})

    # валидация
    if not message or not isinstance(message, str):
        logger.warning(
            "pipeline.validation_fail", extra={"reason": "empty_or_invalid"})
        return {"success": False, "error": "Поле message обязательно и должно быть строкой."}
    if len(message) > 1000:
        logger.warning("pipeline.validation_fail", extra={"reason": "too_long"})
        return {"success": False, "error": "Сообщение не должно превышать 1000 символов."}

    system_prompt = "Ты — полезный ассистент. Ответь кратко, не более 100 слов."
    prompt = build_prompt(message)
    key = make_cache_key(message, settings.llm_model, system_prompt)

    # кеш
    if cache:
        cached = cache.get(key)
        if cached is not None:
            logger.info("cache.hit", extra={"key": key})
            return {"success": True, "answer": cached, "source": "cache"}
        else:
            logger.info("cache.miss", extra={"key": key})

    # вызов LLM
    answer = await llm_with_fallback(prompt)

    # пост-обработка
    answer = answer.strip()
    if not answer:
        answer = "Получен пустой ответ от модели."

    # запись в кеш
    if cache:
        cache.set(key, answer)

    logger.info("pipeline.success")
    return {"success": True, "answer": answer, "source": "llm"}
