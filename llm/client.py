import logging
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from config.settings import settings

logger = logging.getLogger(__name__)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def call_llm(prompt: str) -> str:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
    payload = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0)) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        return content


async def safe_call_llm(prompt: str) -> str:
    try:
        logger.info("llm_call.start")
        result = await call_llm(prompt)
        logger.info("llm_call.success")
        return result
    except httpx.TimeoutException as e:
        # Теперь e явно используется в логе — Flake8 не будет ругаться
        logger.warning(f"llm_call.timeout: {e}")
        raise
    except httpx.HTTPStatusError as e:
        status = e.response.status_code
        if 500 <= status < 600:
            # Используем и status, и e — переменная не пропадает
            logger.warning(f"llm_call.server_error: status={status}, error={e}")
            raise
        logger.error(f"llm_call.client_error: {e}")
        raise ValueError(f"Ошибка API модели: {e}")
    except Exception as e:
        logger.exception("llm_call.unexpected", exc_info=True)
        raise


async def llm_with_fallback(prompt: str) -> str:
    try:
        return await safe_call_llm(prompt)
    except Exception:
        logger.warning("llm_fallback_used")
        return "Сервис временно недоступен, попробуйте позже."
