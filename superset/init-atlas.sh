#!/usr/bin/env bash
set -Eeuo pipefail
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  --set=reader_password="$BLOOMATLAS_SQL_READER_PASSWORD" <<'SQL'
CREATE TABLE seasonal_observations (
  continent text NOT NULL,
  observation_month smallint NOT NULL CHECK (observation_month BETWEEN 0 AND 12),
  species text NOT NULL,
  family text NOT NULL,
  snapshot_version text NOT NULL,
  observation_count integer NOT NULL CHECK (observation_count > 0),
  snapshot_sha256 text NOT NULL
);
\copy seasonal_observations FROM '/seed/seasonal.csv' CSV HEADER
CREATE ROLE atlas_reader LOGIN PASSWORD :'reader_password';
GRANT CONNECT ON DATABASE bloomatlas TO atlas_reader;
GRANT USAGE ON SCHEMA public TO atlas_reader;
GRANT SELECT ON seasonal_observations TO atlas_reader;
SQL
createdb --username "$POSTGRES_USER" --owner "$POSTGRES_USER" superset_meta
