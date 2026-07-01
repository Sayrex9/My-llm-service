import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    llm_api_key = os.getenv("LLM_API_KEY")
    llm_model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    port = int(os.getenv("PORT", 8000))
    cache_ttl_seconds = int(os.getenv("CACHE_TTL_SECONDS", 600))


settings = Settings()
