from datetime import datetime
from app.domain.models.message import Message
from app.domain.ports.faq_port import FAQPort

class ChatService:

    def __init__(self, faq_provider: FAQPort):
        self.faq_provider = faq_provider

    def process_message(self, user: str, content: str):

        message = Message(
            id=None,
            user=user,
            content=content,
            created_at=datetime.utcnow()
        )

        faq_response = self.faq_provider.get_answer(content)

        if faq_response:
            return {
                "type": "faq",
                "message": message,
                "response": faq_response
            }

        return {
            "type": "human",
            "message": message,
            "response": "Tu mensaje fue enviado a soporte."
        }