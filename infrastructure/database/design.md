# Private PostgreSQL

VM3 runs PostgreSQL 16. Bind PostgreSQL to its private interface, enable TLS with a server certificate for its private DNS name, and restrict TCP 5432 to the application VM. The [illustrative client rule](pg_hba.conf.example) uses `hostssl` and SCRAM authentication.

For a separate lab, create an empty `demo_db` database and a dedicated login called `demo_probe` with CONNECT permission and a read-only transaction default. Prompt for its password using the PostgreSQL interactive `\password demo_probe` command. The demo only needs `SELECT 1`. Set `PGSSLMODE=verify-full` and copy the issuing CA's public certificate to the application VM. With certificate verification enabled, use the server hostname covered by its certificate. [PostgreSQL TLS verification](https://www.postgresql.org/docs/16/libpq-ssl.html)

The [local Compose option](../../demo/README.md#optional-local-postgresql) uses a private Docker network without TLS for the disposable single-host demo. The deployed PostgreSQL configuration was unavailable for export.
