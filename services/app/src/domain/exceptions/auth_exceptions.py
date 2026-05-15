from src.domain.exceptions.base import AppError


class InvalidGoogleTokenError(AppError):
    status_code = 401
    message = "Invalid Google authentication token."


class InvalidAccessTokenError(AppError):
    status_code = 401
    message = "Invalid access token."