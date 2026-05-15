from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AssistantChatInput:
    user_id: int
    message: str


@dataclass(frozen=True, slots=True)
class AssistantOperationOutput:
    operation: str
    status: str
    details: dict | None = None


@dataclass(frozen=True, slots=True)
class AssistantChatOutput:
    answer: str
    operations: list[AssistantOperationOutput]