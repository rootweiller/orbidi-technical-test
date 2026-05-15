# Ordibi Frontend

Aplicación web de Ordibi para gestionar tickets de soporte. Está construida con React, TypeScript y Vite, y se conecta al backend de Ordibi para autenticación, tickets, comentarios, adjuntos, asistente y notificaciones realtime.

## Funcionalidades

- Inicio de sesión con Google.
- Listado, búsqueda y filtrado de tickets por estado, prioridad, autor y responsable.
- Creación de tickets con prioridad y asignación.
- Cambio de estado de tickets.
- Comentarios por ticket.
- Carga, descarga y eliminación de archivos adjuntos.
- Panel de asistente conectado al endpoint `/assistant/chat`.
- Notificaciones realtime opcionales mediante AWS AppSync.

## Requisitos

- Node.js 22 o compatible.
- npm.
- Backend de Ordibi disponible, por defecto en `http://localhost:8000/api/v1`.

## Instalación

```bash
npm install
```

## Variables de entorno

Copia el archivo de ejemplo y completa los valores necesarios:

```bash
cp .env.example .env
```

Variables disponibles:

| Variable | Descripción |
| --- | --- |
| `VITE_API_BASE_URL` | URL base de la API. Si no se define, la app usa `http://localhost:8000/api/v1`. |
| `VITE_GOOGLE_CLIENT_ID` | Client ID de Google OAuth usado para renderizar el botón de inicio de sesión. |
| `VITE_APPSYNC_GRAPHQL_URL` | URL GraphQL de AWS AppSync para notificaciones realtime. Si se omite, las notificaciones quedan desactivadas. |
| `VITE_APPSYNC_AUTH_MODE` | Modo de autenticación de AppSync. Valores esperados: `bearer`, `jwt` o `api_key`. Por defecto usa `bearer`. |
| `VITE_APPSYNC_API_KEY` | API key de AppSync cuando `VITE_APPSYNC_AUTH_MODE=api_key`. |
| `VITE_APPSYNC_NOTIFICATIONS_SUBSCRIPTION` | Suscripción GraphQL personalizada para notificaciones. Si se omite, se usa la suscripción por defecto del frontend. |
| `VITE_APPSYNC_NOTIFICATIONS_VARIABLES` | Variables JSON para la suscripción de AppSync. |

Ejemplo mínimo para desarrollo local:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_GOOGLE_CLIENT_ID=tu-google-client-id
```

## Desarrollo

Inicia el servidor de desarrollo:

```bash
npm run dev
```

La app quedará disponible en:

```text
http://localhost:5173
```

El servidor Vite se expone con `--host 0.0.0.0`, por lo que también puede usarse desde contenedores o red local si el entorno lo permite.

## Scripts

| Comando | Descripción |
| --- | --- |
| `npm run dev` | Inicia Vite en modo desarrollo. |
| `npm run build` | Compila TypeScript y genera el build de producción en `dist/`. |
| `npm run preview` | Sirve localmente el build generado por Vite. |
| `npm run lint` | Ejecuta ESLint sobre archivos TypeScript y TSX. |

## Docker

Construir la imagen:

```bash
docker build -t ordibi-frontend .
```

Ejecutar el contenedor:

```bash
docker run --rm -p 5173:5173 --env-file .env ordibi-frontend
```

También puede levantarse desde la raíz del monorepo con Docker Compose:

```bash
docker compose up --build
```

## Integración con la API

El cliente HTTP vive en `src/api.ts` y consume rutas bajo `VITE_API_BASE_URL`.

Endpoints usados por el frontend:

- `GET /health`
- `POST /auth/google`
- `GET /users`
- `GET /users/me`
- `GET /tickets`
- `POST /tickets`
- `PATCH /tickets/{ticket_id}/status`
- `GET /tickets/{ticket_id}/comments`
- `POST /tickets/{ticket_id}/comments`
- `GET /tickets/{ticket_id}/attachments`
- `POST /tickets/{ticket_id}/attachments`
- `GET /attachments/{attachment_id}/download`
- `DELETE /attachments/{attachment_id}`
- `POST /assistant/chat`

Algunos endpoints tienen rutas alternativas de compatibilidad para comentarios y adjuntos.

## Notificaciones realtime

Las notificaciones se configuran en `src/appsync.ts`. Para activarlas, define al menos:

```env
VITE_APPSYNC_GRAPHQL_URL=https://example.appsync-api.region.amazonaws.com/graphql
VITE_APPSYNC_AUTH_MODE=bearer
```

Si `VITE_APPSYNC_GRAPHQL_URL` no está configurada, el frontend mantiene el módulo de notificaciones en estado desactivado sin bloquear el resto de la aplicación.

## Estructura principal

```text
frontend/
├── src/
│   ├── App.tsx       # Interfaz principal y flujos de tickets
│   ├── api.ts        # Cliente HTTP del backend
│   ├── appsync.ts    # Suscripción realtime a notificaciones
│   ├── main.tsx      # Entrada de React
│   └── styles.css    # Estilos globales
├── .env.example
├── Dockerfile
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## Build de producción

```bash
npm run build
```

Para revisar el resultado:

```bash
npm run preview
```

