#!/usr/bin/env bash
# One role and one schema per bounded context: a context cannot read another context's tables.
# Tables come later from Alembic, run with the context's own role.
set -euo pipefail

create_context_schema() {
  local context="$1" password="$2"
  psql --set ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
    --set context="$context" --set password="$password" <<'SQL'
CREATE ROLE :"context" LOGIN PASSWORD :'password';
CREATE SCHEMA :"context" AUTHORIZATION :"context";
ALTER ROLE :"context" SET search_path = :"context";
SQL
}

create_context_schema ticketing "$TICKETING_DB_PASSWORD"
create_context_schema qualification "$QUALIFICATION_DB_PASSWORD"
