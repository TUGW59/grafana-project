"""Local BloomAtlas Superset instance."""
import os
from urllib.parse import quote_plus

SECRET_KEY = os.environ['BLOOMATLAS_SUPERSET_SECRET']
SQLALCHEMY_DATABASE_URI = (
    'postgresql+psycopg2://atlas_owner:'
    f'{quote_plus(os.environ["BLOOMATLAS_SQL_OWNER_PASSWORD"])}'
    '@analytics:5432/superset_meta'
)
