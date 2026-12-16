import pandas as pd
from sqlalchemy import column, create_engine, select, table
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


COLUMNS = [
    "region", "peril", "status", "reported_date", "days_to_report",
    "days_open", "total_paid", "latitude", "longitude",
]


def load_claims(database_url: str, schema: str, source: str) -> pd.DataFrame:
    url = make_url(database_url)
    if url.get_backend_name() not in {"postgres", "postgresql"}:
        raise ArgumentError("The dashboard requires a PostgreSQL URL.")

    engine = create_engine(
        url.set(drivername="postgresql+psycopg2"),
        connect_args={"connect_timeout": 5, "options": "-c default_transaction_read_only=on"},
        hide_parameters=True,
    )
    relation = table(source, *(column(name) for name in COLUMNS), schema=schema)
    try:
        with engine.connect() as connection:
            return pd.read_sql_query(select(relation), connection)
    finally:
        engine.dispose()
