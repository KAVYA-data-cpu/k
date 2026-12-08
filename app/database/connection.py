import os
from urllib.parse import urlsplit, urlunsplit
import psycopg2
from dotenv import load_dotenv

# Keep values injected by Railway (or another host) authoritative. A local
# .env file should only fill variables that are not already set.
load_dotenv()


def _normalize_database_url(database_url):
    """Repair common hosted-Postgres URL mistakes and enforce TLS."""
    database_url = database_url.strip()
    parts = urlsplit(database_url)

    # A missing '?' before query options makes them part of the database name,
    # e.g. /neondbsslmode=require&channel_binding=require.
    if not parts.query and "sslmode=" in parts.path:
        path, query = parts.path.split("sslmode=", 1)
        parts = parts._replace(path=path, query="sslmode=" + query)

    options = [item for item in parts.query.split("&") if item]
    options = [item for item in options if not item.startswith("sslmode=")]
    options.append("sslmode=require")
    return urlunsplit(parts._replace(query="&".join(options)))

def get_connection():
    """
    Creates a fresh connection each time it's called.
    Neon (and most hosted Postgres) closes idle connections
    automatically, so reusing one long-lived connection
    eventually fails with 'connection already closed'.
    A new connection per request avoids that.
    """
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        keys = list(os.environ.keys())
        raise RuntimeError(f"DATABASE_URL is not set! Available keys: {keys}")

    return psycopg2.connect(_normalize_database_url(database_url), sslmode="require")
