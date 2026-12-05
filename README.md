# py.Jira

A Python-based Jira-style project and issue management application.

The initial goal is to build a modular application that supports projects, users, issues, workflows, sprints, and reporting. The architecture will also leave room for integrations with existing Jira environments and AI coding assistants such as OpenAI and Claude.

## Current technology choices

| Area | Technology | Purpose |
|---|---|---|
| Backend API | FastAPI | Build HTTP REST APIs |
| ASGI server | Uvicorn | Run the FastAPI application locally |
| Database | SQLite | Store application data in a local database file; no database server installation is required |
| ORM | SQLAlchemy | Work with database tables through Python models |
| Database migrations | Alembic | Version and apply database schema changes |
| Configuration | pydantic-settings | Load and validate application settings, including `.env` values |
| JWT support | python-jose | Create and validate JSON Web Tokens |
| Password hashing | pwdlib with Argon2 | Hash passwords securely rather than storing plain-text passwords |
| Form uploads | python-multipart | Parse form and file-upload requests in FastAPI |

## Repository layout

The setup instructions in [`SETUP.md`](SETUP.md) create a Python virtual environment and install the backend dependencies. The application source structure will be added as implementation progresses.

A planned structure is:

```text
py.Jira/
├── app/
│   ├── api/
│   ├── core/
│   ├── database/
│   └── modules/
├── migrations/
├── tests/
├── .env
├── .gitignore
├── README.md
└── SETUP.md
```

## Database

The first development version uses SQLite. The database is a local file (planned default: `data/jira_app.db`), so PostgreSQL, SQL Server, Docker, and a cloud database are not prerequisites.

SQLAlchemy provides a database-access layer, and Alembic manages schema migrations. This keeps the application better positioned for a later move to PostgreSQL if the project needs a production database server.

## Getting started

1. Open PowerShell.
2. Change directory to `C:\Dev\py.Jira`.
3. Follow [`SETUP.md`](SETUP.md).
4. Once the application entry point has been created, start it using the run command documented in the implementation instructions.

> The initial setup installs the development dependencies only. It does not create the application modules, database tables, or frontend yet.

## Development principles

- Keep features modular (users, projects, issues, sprints, and workflows).
- Keep database access behind SQLAlchemy models and data-access modules.
- Use Alembic for database schema changes; avoid ad-hoc production schema edits.
- Keep secrets out of source control. Store local configuration in `.env` and commit only a safe `.env.example`.
- Keep AI provider integrations behind interfaces so that OpenAI, Claude, or other providers can be added without coupling core issue-management logic to one provider.
