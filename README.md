# TaskFlow

**TaskFlow** is an open-source task management application evolving from the original KingDei ToDoList project. It is being developed as a practical, self-hostable productivity tool.

> Project status: early development. Features and APIs may change.

## Current features

- User registration and login
- Tasks with due dates and priorities
- Mark tasks as completed and delete or edit them
- Filter and sort tasks
- Dark and light themes

## Technology

- Python and Flask
- Flask-SQLAlchemy
- SQLite by default (PostgreSQL can be configured through `DATABASE_URL`)
- HTML, CSS and vanilla JavaScript

## Requirements

- Python 3.11 or newer
- pip

## Run locally

```bash
git clone https://github.com/KingDei/ToDoList.git
cd ToDoList
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies and configure the application:

```bash
pip install -r requirements.txt
cp .env.example .env
```

Set a unique `SECRET_KEY` in your environment before using the application beyond local development. The app reads environment variables directly; the `.env.example` file is a template, not an automatically loaded configuration file.

Initialize the database and start the server:

```bash
flask --app app shell
```

Inside the Flask shell, run:

```python
from app import db
db.create_all()
exit()
```

Then run:

```bash
flask --app app run
```

Open http://127.0.0.1:5000.

For a production deployment, use a production WSGI server, HTTPS, a strong secret key, secure cookies, and a managed database. Do not use Flask's development server in production.

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Signs session cookies | Random per process; set a persistent secret |
| `DATABASE_URL` | SQLAlchemy database URL | SQLite in `instance/taskflow.db` |
| `HOST` | Development server bind address | `127.0.0.1` |
| `PORT` | Development server port | `5000` |
| `FLASK_DEBUG` | Enables debug mode | `false` |
| `COOKIE_SECURE` | Marks session cookies Secure (HTTPS only) | `false` |

## Development

Run tests:

```bash
pytest
```

Contributions are welcome. Please open an issue to discuss substantial changes before submitting a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Security

Please do not report security vulnerabilities in public issues. Follow [SECURITY.md](SECURITY.md).

## Language

The application interface is currently Spanish. Project documentation is maintained in English, with Spanish guidance added where useful.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
