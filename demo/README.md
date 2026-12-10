# Independent HTTP demo

This Python service serves a static page and health endpoints. It has no Python package dependencies. The container includes the PostgreSQL 16 command-line client for the optional database check.

| Route | Response |
| --- | --- |
| `/` | Demo landing page. |
| `/healthz` | HTTP 200 while the service is serving requests. |
| `/readyz` | HTTP 200 with `database: disabled` or `database: available`, or HTTP 503 with `database: unavailable`. |

Only the database check attempts a PostgreSQL connection. It runs `SELECT 1` with a timeout. The failure response contains no connection diagnostics.

## Standalone

From this directory, with Docker and its Compose plugin available:

```bash
cp -n .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:8088/
curl -fsS http://127.0.0.1:8088/healthz
curl -fsS http://127.0.0.1:8088/readyz
docker compose down
```

Keep `PGHOST` empty for this mode. The host port can be changed with `DEMO_HTTP_PORT` if 8088 is already in use. The service binds to the host's IPv4 loopback interface.

## Optional local PostgreSQL

Use a private `.env` for disposable demo credentials. Generate two separate values and put them into `POSTGRES_PASSWORD` and `DEMO_DB_PASSWORD`, respectively.

```bash
umask 077
cp -n .env.example .env
chmod 600 .env
openssl rand -hex 32
openssl rand -hex 32
```

```bash
docker compose -f compose.yaml -f compose.postgres.yaml config --quiet
docker compose -f compose.yaml -f compose.postgres.yaml up -d --build --wait
curl -fsS http://127.0.0.1:8088/readyz
docker compose -f compose.yaml -f compose.postgres.yaml down
```

Expect `database: available`. PostgreSQL runs on a private Compose network without a published port. On the first startup with an empty volume, the initialization script creates the limited probe role. `down` retains the named data volume. To discard that demo database, use `down --volumes` with both Compose files after confirming the data is disposable. Changing the passwords in `.env` after initialization does not rotate credentials already stored in PostgreSQL.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The tests process HTTP requests in memory. They verify database response handling with a mocked PostgreSQL client. The local Compose procedure above tests a real database when Docker is available. For a separate PostgreSQL server with certificate verification, see the [lab deployment runbook](../docs/deployment.md).
