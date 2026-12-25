# TaskFlow v1.0.0

[Español](README.es.md) · [English](README.md)

## Español

Primera versión de TaskFlow para uso local. Crea una cuenta y organiza tus tareas por fecha, prioridad o estado. La interfaz en español incluye temas claro y oscuro y se adapta a pantallas móviles.

- Instalación con Python o Docker Compose. Usa una clave SECRET_KEY propia.
- Cada cuenta accede únicamente a sus tareas. La aplicación valida las solicitudes con CSRF.
- La base local se crea en instance/taskflow.db. Docker utiliza un volumen propio. Los datos del antiguo todo.db no se importan automáticamente.
- El orden por arrastre es temporal. El resto de las funciones se puede usar sin cargar SortableJS.

## English

First local-first release of TaskFlow. Register an account, create tasks, set due dates and priorities, and filter by completion status. The responsive Spanish interface supports light and dark themes.

- Install with Python or Docker Compose and configure your own SECRET_KEY.
- Account-scoped tasks and CSRF protection.
- Local SQLite data lives in instance/taskflow.db. Docker uses a separate volume. There is no automatic import from the legacy todo.db.
- Drag order is temporary. Core task management works without SortableJS.
