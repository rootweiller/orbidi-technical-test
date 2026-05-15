from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GoogleLoginInput:
    id_token: str


@dataclass(frozen=True, slots=True)
class AuthUserOutput:
    id: int
    email: str
    full_name: str
    avatar_url: str | None


@dataclass(frozen=True, slots=True)
class AuthTokenOutput:
    access_token: str
    token_type: str
    user: AuthUserOutput