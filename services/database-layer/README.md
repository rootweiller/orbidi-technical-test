# database_layer

Capa de acceso a datos para el servicio de tickets y notificaciones basada en SQLAlchemy AsyncIO.

## Descripción

Este paquete proporciona modelos de base de datos, fábrica de motor y sesión asíncrona para un backend PostgreSQL. Incluye soporte para:

- Tickets con estado y prioridad.
- Usuarios con relaciones de autor/asignado.
- Comentarios de ticket.
- Adjuntos de ticket.
- Notificaciones asociadas a usuario y ticket.
- Alembic para migraciones de esquema.

## Requisitos

- Python 3.12
- PostgreSQL

## Instalación

Usando Poetry:

```bash
poetry install
```

## Configuración

Crea una URL de base de datos compatible con SQLAlchemy AsyncIO. Ejemplo:

```bash
postgresql+asyncpg://usuario:contraseña@localhost:5432/mi_base_de_datos
```

## Uso básico

```python
from database_layer.session import create_engine, create_session_factory, get_session
from database_layer.models.ticket_model import TicketModel

engine = create_engine("postgresql+asyncpg://user:pass@localhost:5432/dbname")
session_factory = create_session_factory(engine)

async def main():
    async for session in get_session(session_factory):
        nuevo_ticket = TicketModel(
            title="Ejemplo",
            description="Descripción del ticket",
            author_id=1,
        )
        session.add(nuevo_ticket)
        await session.commit()
```

## Modelos

### `UserModel`

Campos principales:

- `id`
- `google_sub`
- `email`
- `full_name`
- `avatar_url`
- `created_at`, `updated_at`

Relaciones:

- `authored_tickets`
- `assigned_tickets`
- `comments`
- `attachments`
- `notifications`

### `TicketModel`

Campos principales:

- `id`
- `title`
- `description`
- `author_id`
- `assignee_id`
- `status`
- `priority`
- `created_at`, `updated_at`

Relaciones:

- `author`
- `assignee`
- `comments`
- `attachments`
- `notifications`

Enums:

- `TicketStatusEnum`: `OPEN`, `IN_PROGRESS`, `IN_REVIEW`, `CLOSED`
- `TicketPriorityEnum`: `LOW`, `MEDIUM`, `HIGH`, `URGENT`

### `TicketCommentModel`

Campos:

- `ticket_id`
- `author_id`
- `body`
- `created_at`

### `TicketAttachmentModel`

Campos:

- `ticket_id`
- `uploaded_by_id`
- `filename`
- `content_type`
- `size_bytes`
- `storage_key`
- `created_at`

### `NotificationModel`

Campos:

- `user_id`
- `ticket_id`
- `type`
- `title`
- `message`
- `read_at`
- `created_at`

Enum:

- `NotificationTypeEnum`: `TICKET_ASSIGNED`, `TICKET_COMMENTED`, `TICKET_STATUS_CHANGED`

## Migraciones

Para generar y aplicar migraciones con Alembic:

```bash
poetry run alembic -c alembic.ini revision --autogenerate -m "mensaje"
poetry run alembic -c alembic.ini upgrade head
```

## Pruebas

Ejecutar pruebas con pytest:

```bash
poetry run pytest
```

## Formato y estilo

Para mantener el estilo de desarrollo:

```bash
poetry run black .
poetry run isort .
poetry run flake8 .
```

## Contribuciones

- Abrir issues para errores o nuevas características.
- Crear ramas de feature a partir de la rama principal.
- Asegurarse de que las pruebas se ejecuten correctamente antes de enviar pull requests.
