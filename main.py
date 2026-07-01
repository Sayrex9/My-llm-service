import logging
import uvicorn
from fastapi import FastAPI
from api.router import router
from services.chat_service import init_cache
from config.settings import settings

app = FastAPI()
app.include_router(router)

# настройка логов
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s:%(funcName)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)


@app.on_event("startup")
def startup():
    init_cache()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.port)
