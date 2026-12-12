#!/usr/bin/env bash
set -Eeuo pipefail
superset db upgrade
superset init
python - <<'PY'
from os import environ
from sqlalchemy.engine.url import URL
from superset.app import create_app

app = create_app()
with app.app_context():
    from superset.extensions import appbuilder, db
    from superset.models.core import Database
    from superset.connectors.sqla.models import SqlaTable
    manager = appbuilder.sm
    admin = manager.find_user(username='admin')
    if admin is None:
        admin = manager.add_user('admin', 'BloomAtlas', 'Admin', 'admin@example.invalid',
                                 manager.find_role('Admin'), environ['BLOOMATLAS_SUPERSET_PASSWORD'])
        if admin is None:
            raise RuntimeError('Could not initialize local admin')
    database = db.session.query(Database).filter_by(database_name='BloomAtlas analytics').one_or_none()
    if database is None:
        url = URL.create('postgresql+psycopg2', username='atlas_reader',
                         password=environ['BLOOMATLAS_SQL_READER_PASSWORD'],
                         host='analytics', database='bloomatlas')
        database = Database(database_name='BloomAtlas analytics')
        database.set_sqlalchemy_uri(url.render_as_string(hide_password=False))
        db.session.add(database)
        db.session.commit()
    dataset = db.session.query(SqlaTable).filter_by(database_id=database.id, table_name='seasonal_observations').one_or_none()
    if dataset is None:
        dataset = SqlaTable(database=database, table_name='seasonal_observations', schema='public', owners=[admin])
        db.session.add(dataset)
        dataset.fetch_metadata()
        db.session.commit()
PY
exec gunicorn --bind 0.0.0.0:8088 --workers 1 --threads 4 --timeout 120 'superset.app:create_app()'
