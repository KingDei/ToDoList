# Contributing

Thank you for considering a contribution to TaskFlow.

## Before you start

- Search existing issues and pull requests.
- Open an issue before substantial changes so the scope can be discussed.
- Keep changes focused and explain the problem they solve.

## Development setup

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set a local secret key.
4. Initialize the database using the README instructions.
5. Run the test suite with `python -m pytest -q`.

## Pull requests

- Include tests for bug fixes and new behavior.
- Update documentation when behavior or configuration changes.
- Keep commits clear and focused.
- Never commit secrets, local databases, or personal data.

## Cómo contribuir

1. Revisa los reportes existentes. Para cambios grandes, abre una propuesta antes de programar.
2. Sigue la [guía en español](README.es.md) y crea una rama para tu cambio.
3. Agrega una prueba que reproduzca el problema y ejecuta `python -m pytest -q`.
4. Si cambias la interfaz, verifica el flujo en móvil y escritorio. Adjunta capturas sin datos personales.
5. Abre un PR con el problema, la solución y los pasos para verificarla. Excluye claves, archivos de entorno y bases de datos.
