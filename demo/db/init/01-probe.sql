\getenv probe_password DEMO_DB_PASSWORD

CREATE ROLE demo_probe LOGIN PASSWORD :'probe_password';
REVOKE CONNECT, TEMPORARY ON DATABASE demo_db FROM PUBLIC;
GRANT CONNECT ON DATABASE demo_db TO demo_probe;
ALTER ROLE demo_probe SET default_transaction_read_only = on;
