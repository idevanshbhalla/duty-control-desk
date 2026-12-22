import psycopg

from dutydesk.config import Settings


def connect() -> psycopg.Connection:
    return psycopg.connect(Settings().database_url, connect_timeout=5)
