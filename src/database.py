from contextlib import contextmanager
from collections.abc import Iterator

import pyodbc

from src.config import DatabaseConfig


@contextmanager
def get_connection(config: DatabaseConfig) -> Iterator[pyodbc.Connection]:
    try:
        connection = pyodbc.connect(config.connection_string(), timeout=10)
    except pyodbc.Error as exc:
        raise ConnectionError(
            "Could not connect to SQL Server. Check that SQL Server is running, "
            "the ODBC driver is installed, and the .env settings are correct."
        ) from exc

    try:
        yield connection
    finally:
        connection.close()

