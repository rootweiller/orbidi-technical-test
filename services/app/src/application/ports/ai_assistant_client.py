from abc import ABC, abstractmethod

from src.application.dto.assistant_dto import (
    AssistantChatInput,
    AssistantChatOutput,
)


class AiAssistantClient(ABC):
    @abstractmethod
    async def chat(
            self,
            data: AssistantChatInput,
    ) -> AssistantChatOutput:
        raise NotImplementedError