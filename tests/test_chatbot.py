import httpx
import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.exceptions import SDMSTAWSILTechException
from app.main import app
from app.modules.chatbot.mapper import to_chatbot_response
from app.modules.chatbot.schemas import ChatbotRequest
from app.modules.chatbot.service import ChatbotService


@pytest.fixture
def configured_llm(monkeypatch):
    monkeypatch.setattr(
        settings, "LLM_API_URL", "https://llm.example/v1/chat/completions"
    )
    monkeypatch.setattr(settings, "LLM_API_KEY", "test-token")
    monkeypatch.setattr(settings, "LLM_MODEL", "test-model")


def test_chatbot_request_trims_message_and_rejects_blank_input():
    assert ChatbotRequest(message="  Bonjour  ").message == "Bonjour"

    with pytest.raises(ValueError):
        ChatbotRequest(message="   ")


def test_chatbot_mapper_extracts_reply():
    response = to_chatbot_response(
        {"choices": [{"message": {"content": "  Bonjour !  "}}]}
    )

    assert response.reply == "Bonjour !"


def test_chatbot_service_sends_configured_request(monkeypatch, configured_llm):
    request_data = {}

    def fake_post(url, **kwargs):
        request_data["url"] = url
        request_data.update(kwargs)
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Réponse"}}]},
        )

    monkeypatch.setattr("app.modules.chatbot.service.httpx.post", fake_post)
    response = ChatbotService().chat(ChatbotRequest(message="Bonjour"))

    assert response.reply == "Réponse"
    assert request_data["url"] == "https://llm.example/v1/chat/completions"
    assert request_data["headers"]["Authorization"] == "Bearer test-token"
    assert request_data["json"]["model"] == "test-model"
    assert request_data["json"]["messages"] == [
        {"role": "user", "content": "Bonjour"}
    ]


def test_chatbot_service_maps_provider_errors_to_bad_gateway(
    monkeypatch, configured_llm
):
    def failed_post(*args, **kwargs):
        raise httpx.ConnectError("upstream unavailable")

    monkeypatch.setattr("app.modules.chatbot.service.httpx.post", failed_post)

    with pytest.raises(SDMSTAWSILTechException) as error:
        ChatbotService().chat(ChatbotRequest(message="Bonjour"))

    assert error.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_chatbot_endpoint_requires_authentication():
    with TestClient(app) as client:
        response = client.post("/chatbot/", json={"message": "Bonjour"})

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
