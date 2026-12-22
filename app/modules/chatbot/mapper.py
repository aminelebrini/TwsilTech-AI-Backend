from app.modules.chatbot.schemas import ChatbotResponse


def to_chatbot_response(payload: object) -> ChatbotResponse:
    if not isinstance(payload, dict):
        raise ValueError("La réponse du fournisseur est invalide.")

    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("La réponse du fournisseur ne contient aucun choix.")

    choice = choices[0]
    if not isinstance(choice, dict):
        raise ValueError("Le choix du fournisseur est invalide.")

    message = choice.get("message")
    if not isinstance(message, dict):
        raise ValueError("Le message du fournisseur est invalide.")

    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Le fournisseur a retourné un message vide.")

    return ChatbotResponse(reply=content.strip())
