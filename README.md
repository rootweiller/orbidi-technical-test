# Ordibi Monorepo

Este repositorio contiene la aplicación **Ordibi**, un monorepo que agrupa:

- `frontend/`: aplicación cliente React + Vite
- `services/app/`: servicio backend FastAPI
- `services/database-layer/`: capa de persistencia y migraciones SQLAlchemy/Alembic
- `services/notifications/`: módulos y recursos para notificaciones
- `infrastructure/`: infraestructura y apoyo del proyecto
- `docker-compose.yml`: orquesta los servicios para desarrollo local

## Arquitectura general

- El frontend se comunica con el backend mediante `VITE_API_BASE_URL`.
- El backend usa FastAPI, gestiona autenticación, tickets, comentarios, archivos adjuntos y asistentes.
- La base de datos PostgreSQL se define en Docker Compose y se expone en `5432`.
- `services/app` depende de `services/database-layer` como paquete local para la capa de datos.

## Tecnologías principales

- Frontend: React, Vite, TypeScript
- Backend: FastAPI, Pydantic, Uvicorn
- Base de datos: PostgreSQL
- ORM: SQLAlchemy
- Migraciones: Alembic
- Autenticación: JWT, Google OAuth
- Integraciones: OpenAI, Google Auth

## Servicios Docker

El `docker-compose.yml` define tres contenedores principales:

- `ordibi-db`: PostgreSQL
- `ordibi-backend`: FastAPI + Uvicorn
- `ordibi-frontend`: Vite dev server

El backend usa `services/app/Dockerfile` y el frontend usa `frontend/Dockerfile`.

### Backend Dockerfile

- Base: `python:3.13-slim`
- Instala Poetry y dependencias principales
- Copia el paquete local `services/database-layer`
- Expone el puerto `8000`
- Inicia `uvicorn src.main:app --host 0.0.0.0 --port 8000`

### Frontend Dockerfile

- Base: `node:22-alpine`
- Instala dependencias desde `package.json`
- Expone el puerto `5173`
- Inicia `npm run dev -- --host 0.0.0.0`

## Requisitos

- Docker
- Docker Compose
- `.env` en la raíz del repositorio con las variables necesarias

### Ejemplo de `.env`

```env
POSTGRES_DB=ordibi_dev
POSTGRES_USER=postgres
POSTGRES_PASSWORD=changeme
POSTGRES_PORT=5432
DATABASE_URL=postgresql+asyncpg://postgres:changeme@db:5432/ordibi_dev
APP_ENV=local
DEBUG=true
API_PREFIX=/api/v1
JWT_SECRET_KEY=change-this-secret
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440
GOOGLE_CLIENT_ID=
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

> No incluyas secretos reales en el repositorio.

## Levantar el proyecto localmente

Desde la raíz del repositorio:

```bash
docker compose up --build
```

Para apagar los servicios:

```bash
docker compose down
```

## Acceder al proyecto

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- Documentación FastAPI: `http://localhost:8000/docs`

## Captura de pantalla

A continuación se muestra una vista del tablero de tickets en el frontend:

![Interfaz de Tickets](docs/screenshots/tickets-dashboard.jpeg)

## Comandos de desarrollo

### Frontend

```bash
cd frontend
npm install
npm run dev
npm run build
npm run lint
```

### Backend

```bash
cd services/app
poetry install
poetry run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### Base de datos / migraciones

```bash
cd services/database-layer
poetry install
poetry run alembic upgrade head
```

## Rutas principales del backend

El backend expone rutas agrupadas por:

- `health`
- `auth`
- `users`
- `tickets`
- `comments`
- `attachments`
- `notifications`
- `assistant`

## Notas importantes

- `services/app` depende de `services/database-layer` como paquete local dentro de Poetry.
- El contenedor backend monta el código fuente para recarga en caliente durante el desarrollo.
- El frontend debe usar `VITE_API_BASE_URL` para resolver la API correctamente.
- La versión actual del backend es `0.1.0`.

## Siguientes pasos recomendados

1. Crear un archivo `.env` con los valores locales.
2. Ejecutar `docker compose up --build`.
3. Visitar `http://localhost:5173` y `http://localhost:8000/docs`.
4. Revisar `services/database-layer/alembic/versions` para las migraciones.
