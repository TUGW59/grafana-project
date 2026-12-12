FROM python:3.10-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends g++ \
    && rm -rf /var/lib/apt/lists/*
COPY constraints-4.1.2.txt /opt/bloomatlas/constraints.txt
RUN python -m pip install -c /opt/bloomatlas/constraints.txt \
    apache-superset==4.1.2 psycopg2-binary==2.9.10 gunicorn==22.0.0
