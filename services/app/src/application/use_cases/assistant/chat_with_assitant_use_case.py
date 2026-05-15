from src.application.dto.assistant_dto import (
    AssistantChatInput,
    AssistantChatOutput,
)
from src.application.ports.ai_assistant_client import AiAssistantClient


class ChatWithAssistantUseCase:
    def __init__(self, ai_assistant_client: AiAssistantClient) -> None:
        self.ai_assistant_client = ai_assistant_client

    async def execute(
            self,
            data: AssistantChatInput,
    ) -> AssistantChatOutput:
        return await self.ai_assistant_client.chat(data)