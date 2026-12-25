# TaskFlow

[English](README.md) · [Contribuir](CONTRIBUTING.md) · [Licencia MIT](LICENSE)

TaskFlow permite organizar tareas por fecha, prioridad y estado. Cada cuenta tiene su propia lista. Puedes editar el texto, completar y reabrir tareas, filtrar pendientes y elegir un tema claro u oscuro. El proyecto está en desarrollo.

## Preparación

Para probar la versión en revisión, clona la rama del PR.

```bash
git clone -b feat/taskflow-foundation https://github.com/KingDei/ToDoList.git
cd ToDoList
cp .env.example .env
```

Si ya tienes un archivo `.env`, consérvalo. Genera una clave con `python -c "import secrets; print(secrets.token_hex(32))"` o `openssl rand -hex 32`. Pega el resultado después de `SECRET_KEY=` en `.env`. Mantén ese archivo fuera de Git.

## Con Docker Compose v2

Ejecuta `docker compose up --build -d` y abre http://127.0.0.1:8000. El contenedor crea las tablas al iniciar. Para consultar los registros usa `docker compose logs web`. Para detenerlo usa `docker compose down`. El volumen conserva tus datos entre reinicios. La opción `-v` elimina el volumen y sus datos.

## Con Python 3.11 o superior

Crea un entorno con `python -m venv .venv`. Actívalo con `source .venv/bin/activate` en macOS o Linux, o con `.venv\Scripts\Activate.ps1` en PowerShell.

```bash
python -m pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run
```

Abre http://127.0.0.1:5000. La instalación local guarda los datos en `instance/taskflow.db`. Docker usa un volumen independiente. El comando `init-db` crea las tablas faltantes y conserva las existentes. Los cambios de esquema requieren una migración aparte.

## Primera prueba

Regístrate con una contraseña de al menos 12 caracteres e inicia sesión. Agrega una tarea con fecha, edita el texto y comprueba que la fecha se conserve. Márcala como completada y revisa el filtro de pendientes. El orden manual por arrastre es temporal y requiere que cargue SortableJS.

Para ejecutar las pruebas usa `python -m pytest -q`. Las pruebas usan SQLite en memoria. Consulta [SECURITY.md](SECURITY.md) para informar problemas de seguridad en privado. La configuración incluida está pensada para uso local.
