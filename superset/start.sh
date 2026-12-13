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
    if environ.get('BLOOMATLAS_AUTO_CHART') == '1':
        import json
        from superset.models.slice import Slice
        name = 'BloomAtlas Seasonal Observation Atlas'
        viz = 'bloomatlas-seasonal-atlas'
        chart = db.session.query(Slice).filter_by(
            datasource_id=dataset.id, datasource_type='table', slice_name=name
        ).one_or_none()
        if chart is None:
            chart = Slice(
                slice_name=name, datasource_id=dataset.id,
                datasource_type='table', datasource_name=dataset.table_name,
                viz_type=viz, owners=[admin],
                description='Recorded observations by continent and observation month. Developed by Tuğçe Topuz.',
                params=json.dumps(dict(
                    datasource=f'{dataset.id}__table', viz_type=viz,
                    time_range='No filter', adhoc_filters=[], display_percent=False,
                    row_limit=1000,
                )),
            )
            db.session.add(chart)
            db.session.commit()
        elif chart.viz_type != viz:
            raise RuntimeError('Existing chart has unexpected visualization type')
        print(f'BloomAtlas chart: /explore/?slice_id={chart.id}', flush=True)
PY
exec gunicorn --bind 0.0.0.0:8088 --workers 1 --threads 4 --timeout 120 'superset.app:create_app()'
