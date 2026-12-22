import httpx
from fastapi import status

from app.core.config import settings
from app.core.exceptions import SDMSTAWSILTechException
from app.core.logging import logger
from app.modules.chatbot import mapper
from app.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse


class ChatbotService:
    def chat(self, payload: ChatbotRequest) -> ChatbotResponse:
        try:
            response = httpx.post(
                settings.LLM_API_URL,
                headers={"Authorization": f"Bearer {settings.LLM_API_KEY}"},
                json={
                    "model": settings.LLM_MODEL,
                    "messages": [{"role": "user", "content": payload.message}],
                    "stream": False,
                },
                timeout=settings.LLM_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            provider_payload = response.json()
        except httpx.HTTPError as exc:
            logger.error("Chatbot provider request failed: %s", type(exc).__name__)
            raise SDMSTAWSILTechException(
                "Le service chatbot est momentanément indisponible.",
                status.HTTP_502_BAD_GATEWAY,
            ) from exc
        except ValueError as exc:
            logger.error("Chatbot provider returned invalid JSON.")
            raise SDMSTAWSILTechException(
                "Le service chatbot a retourné une réponse invalide.",
                status.HTTP_502_BAD_GATEWAY,
            ) from exc

        try:
            return mapper.to_chatbot_response(provider_payload)
        except ValueError as exc:
            logger.error("Chatbot provider returned an invalid chat response.")
            raise SDMSTAWSILTechException(
                "Le service chatbot a retourné une réponse invalide.",
                status.HTTP_502_BAD_GATEWAY,
            ) from exc
