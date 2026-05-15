from pydantic import BaseModel, Field


class AssistantChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class AssistantOperationResponse(BaseModel):
    operation: str
    status: str
    details: dict | None = None


class AssistantChatResponse(BaseModel):
    answer: str
    operations: list[AssistantOperationResponse] = []