from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GoogleUserInfo:
    google_sub: str
    email: str
    full_name: str
    avatar_url: str | None = None


class GoogleAuthClient(ABC):
    @abstractmethod
    async def verify_id_token(self, id_token: str) -> GoogleUserInfo:
        raise NotImplementedError