from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from services.chat_service import chat_pipeline

router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)


@router.post("/chat")
async def chat(req: ChatRequest):
    result = await chat_pipeline(req.message)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    return result
