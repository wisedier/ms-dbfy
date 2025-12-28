import contextlib
import pathlib
import sqlite3


def init_db(db_file: pathlib.Path, schema_file: pathlib.Path):
    connection = sqlite3.connect(db_file)
    cursor = connection.cursor()
    cursor.execute(f"PRAGMA foreign_keys = ON")

    with schema_file.open("r", encoding="utf-8") as f:
        schema_script = f.read()
        cursor.executescript(schema_script)

    connection.commit()
    return connection



def create_connection(db_file: pathlib.Path) -> sqlite3.Connection:
    return sqlite3.connect(db_file, check_same_thread=False)


@contextlib.contextmanager
def begin_transaction(connection: sqlite3.Connection):
    cursor = connection.cursor()
    yield cursor
    cursor.close
