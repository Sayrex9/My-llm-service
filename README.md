# my_llm_service

Минимальный сервис с LLM: валидация, retry, fallback, кеш, логи.

## Установка

1. Клонируйте репозиторий.
2. Создайте виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # Windows MINGW64: source venv/bin/activate
   ```
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Создайте файл `.env` в корне проекта и добавьте:
(этот файл не попадает в репозиторий).
Пример содержимого (подставьте свой ключ вместо `sk-xxx`):
   ```env
   LLM_API_KEY=sk-xxx
   LLM_MODEL=gpt-4o-mini
   PORT=8000
   CACHE_TTL_SECONDS=600
   ```
   ⚠️ **Важно**: Никогда не коммитьте файл `.env`. Он добавлен в `.gitignore`, чтобы секретные ключи не попали в публичный репозиторий.

## Запуск
   ```bash
   python main.py
   ```
Сервис доступен по адресу: ```http://localhost:8000```

## API

POST ```/chat```

Тело запроса (JSON):

```json
{"message": "Кратко расскажи про принципы REST API."}
```

### Ответ:

```json
{
  "success": true,
  "answer": "...",
  "source": "cache" или "llm"
}
```
При ошибке валидации возвращается HTTP 400 с понятным сообщением. При недоступности модели — HTTP 503 (fallback внутри ответа).

## Автор
*Danila K.*