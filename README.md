# Expense Tracker — CS 333

Starter application implementing the revised design. Python 3.12, Flask, PostgreSQL and Docker Compose.

## Run locally (PowerShell)

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
```

Open http://localhost:8000. PostgreSQL runs in its own container with persistent storage and no published host port, avoiding conflicts with existing PostgreSQL installations. The example password is local development only; use URL-safe characters for the password in this Compose setup. Stop with `docker compose down` (keeps data).

## Planned next steps

1. Verify all application features locally.
2. Add isolated unittest tests for app, service and database modules. Measure only unit tests: `coverage run --source=app,expense_service,database -m unittest discover -s tests/unit` then `coverage report --fail-under=75`.
3. Add the five integration tests from the revised design using Flask test client, real service/database and a dedicated PostgreSQL test database. Never use the application database for destructive test cleanup.
4. Configure GitHub Actions on push/pull request with a hosted runner and PostgreSQL service. Failed tests or coverage must block packaging and deployment.
5. Build/publish to GHCR and automatically deploy to a separate Docker-capable target. Target and credentials still need to be selected/configured.

No CI workflow or tests are implemented yet. The empty folders are placeholders for the next phase.
