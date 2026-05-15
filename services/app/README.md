# Orbidi Ticketing API

API de servicio construida con FastAPI para administrar tickets, usuarios, comentarios, adjuntos, notificaciones y un asistente basado en IA.

## Descripción

Este proyecto es la implementación del servicio de backend para un sistema de tickets técnicos. Está basado en una arquitectura limpia con capas de presentación, aplicación, dominio e infraestructura.

## Características

- Autenticación y autorización con JWT
- Gestión de usuarios y tickets
- Comentarios y adjuntos en tickets
- Notificaciones plug-in (local / AppSync)
- Asistente IA con OpenAI
- Configuración basada en entorno con `.env`
- Almacenamiento de archivos local

## Estructura del proyecto

- `main.py` - punto de entrada de la aplicación FastAPI
- `src/settings.py` - configuración y variables de entorno
- `src/presentation/api` - routers, dependencias y manejo de errores
- `src/application` - casos de uso, DTOs y puertos de la aplicación
- `src/domain` - entidades, eventos, excepciones y enums del dominio
- `src/infrastructure` - clientes externos, persistencia, notificaciones y almacenamiento
- `storage/uploads` - almacenamiento local de archivos subidos

## Requisitos

- Python 3.12
- PostgreSQL (u otro compatible con `asyncpg` y SQLAlchemy)
- Acceso al directorio de proyecto

## Instalación

```bash
cd /home/rootweiller/Work/Ordibi/services/app
poetry install
```

## Configuración

Cree un archivo `.env` en la raíz del proyecto con las variables que necesita cambiar, por ejemplo:

```env
APP_ENV=local
DEBUG=true
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/test
JWT_SECRET_KEY=your_secret_key
GOOGLE_CLIENT_ID=your_google_client_id
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-3.5-turbo
LOCAL_STORAGE_PATH=storage/uploads
NOTIFICATION_BACKEND=local
```

## Ejecución

```bash
poetry run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Después de iniciar la aplicación, la API estará disponible en `http://127.0.0.1:8000`.

## Rutas principales

La API usa el prefijo por defecto `/api/v1`.

- `GET /api/v1/health` - estado de salud
- `POST /api/v1/auth` - autenticación y login
- `GET|POST /api/v1/users` - usuarios
- `GET|POST /api/v1/tickets` - tickets
- `POST /api/v1/tickets/{ticket_id}/comments` - comentarios
- `POST /api/v1/attachments` - adjuntar archivos
- `GET /api/v1/notifications` - notificaciones
- `POST /api/v1/assistant` - interacción con asistente IA

## Pruebas

```bash
poetry run pytest
```

## Desarrollo

- Usa `ruff` para linting
- Usa `mypy` para comprobación de tipos
- Sigue las definiciones de dominio y la separación de capas para nuevas funcionalidades

## Notas

- El proyecto utiliza `database-layer` como dependencia de desarrollo vía `path`, por lo que debe estar disponible en `../database-layer`
- El valor de `JWT_SECRET_KEY` debe cambiarse en producción
- En local, `notification_backend` se usa por defecto como `local`

## Licencia

Licencia no especificada.
