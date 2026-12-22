from fastapi import APIRouter, Depends

from app.modules.auth.models import User
from app.modules.auth.security import get_current_user
from app.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


def get_chatbot_service() -> ChatbotService:
    return ChatbotService()


@router.post("/", response_model=ChatbotResponse)
def chat(
    payload: ChatbotRequest,
    service: ChatbotService = Depends(get_chatbot_service),
    _: User = Depends(get_current_user),
) -> ChatbotResponse:
    return service.chat(payload)
