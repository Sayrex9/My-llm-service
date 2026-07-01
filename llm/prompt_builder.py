def build_prompt(user_message: str) -> str:
    system_instruction = "Ты — полезный ассистент. Ответь кратко, не более 100 слов."
    return f"{system_instruction}\n\nПользователь: {user_message}"
