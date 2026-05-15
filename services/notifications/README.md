# Notifications Service

Este repositorio contiene el esquema GraphQL para el servicio de notificaciones de Ordibi.

## Estructura del proyecto

- `appsync/schema.graphql`: esquema principal de GraphQL para AppSync.
- `appsync/__init__.py`: placeholder de paquete Python.

## Descripción

El servicio expone un API GraphQL con soporte para:

- Consultas (`Query`)
  - `health`: retorna el estado del servicio.
- Mutaciones (`Mutation`)
  - `publishNotification(input: PublishNotificationInput!)`: publica un evento de notificación.
- Suscripciones (`Subscription`)
  - `onNotification(userId: ID!)`: recibe notificaciones en tiempo real para un usuario específico.

## Tipos clave

- `PublishNotificationInput`: datos necesarios para publicar una notificación.
- `NotificationEvent`: payload del evento de notificación.
- `NotificationType`: enum de tipos de notificación soportados:
  - `TICKET_ASSIGNED`
  - `TICKET_COMMENTED`
  - `TICKET_STATUS_CHANGED`

## Uso

Este esquema está pensado para ser integrado con AWS AppSync o cualquier servicio compatible con GraphQL.

### Pasos generales

1. Importar `appsync/schema.graphql` en tu configuración de AppSync.
2. Implementar resolvers para `health`, `publishNotification` y `onNotification`.
3. Asegurar que la suscripción `onNotification` esté enlazada con la mutación `publishNotification`.

## Notas

- El archivo `appsync/__init__.py` se incluye para tratar `appsync` como un paquete Python si se requiere.
- No hay dependencias adicionales definidas en este repositorio.
