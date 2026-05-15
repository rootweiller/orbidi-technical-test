from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.settings import get_settings
from src.presentation.api.error_handlers import register_error_handlers
from src.presentation.api.routers import health_router, auth_router, users_router, tickets_router, comments_router, \
    attachments_router, notifications_router, assistant_router


settings = get_settings()


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(
    health_router.router,
    prefix=settings.api_prefix,
    tags=["health"],
)
app.include_router(
    auth_router.router,
    prefix=f"{settings.api_prefix}/auth",
    tags=["auth"],
)
app.include_router(
    users_router.router,
    prefix=f"{settings.api_prefix}/users",
    tags=["users"],
)
app.include_router(
    tickets_router.router,
    prefix=f"{settings.api_prefix}/tickets",
    tags=["tickets"],
)
app.include_router(
    comments_router.router,
    prefix=f"{settings.api_prefix}/tickets",
    tags=["comments"],
)
app.include_router(
    attachments_router.router,
    prefix=f"{settings.api_prefix}",
    tags=["attachments"],
)
app.include_router(
    notifications_router.router,
    prefix=f"{settings.api_prefix}/notifications",
    tags=["notifications"],
)
app.include_router(
    assistant_router.router,
    prefix=f"{settings.api_prefix}/assistant",
    tags=["assistant"],
)