from src.presentation.api.routers import assistant_router
from src.presentation.api.routers import attachments_router
from src.presentation.api.routers import auth_router
from src.presentation.api.routers import comments_router
from src.presentation.api.routers import health_router
from src.presentation.api.routers import notifications_router
from src.presentation.api.routers import tickets_router
from src.presentation.api.routers import users_router

__all__ = [
    "assistant_router",
    "attachments_router",
    "auth_router",
    "comments_router",
    "health_router",
    "notifications_router",
    "tickets_router",
    "users_router",
]