from pydantic import BaseModel, Field, field_validator


class ChatbotRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        message = value.strip()
        if not message:
            raise ValueError("Le message ne peut pas être vide.")
        return message


class ChatbotResponse(BaseModel):
    reply: str
