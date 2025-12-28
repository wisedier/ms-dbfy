import sqlite3

from database import begin_transaction
from schema import Document, Tag, Task


def find_all_documents(connection: sqlite3.Connection) -> list[Document]:
    with begin_transaction(connection) as cursor:
        cursor.execute("SELECT * FROM documents")
        return [Document.from_entity(row) for row in cursor.fetchall()]


def search_documents_by_content(connection: sqlite3.Connection, content: str) -> list[Document]:
    with begin_transaction(connection) as cursor:
        cursor.execute("SELECT * FROM documents WHERE content LIKE ?", (f"%{content}%",))
        return [Document.from_entity(row) for row in cursor.fetchall()]


def search_documents_by_path(connection: sqlite3.Connection, path: str) -> list[Document]:
    with begin_transaction(connection) as cursor:
        cursor.execute("SELECT * FROM documents WHERE file_path LIKE ?", (f"%{path}%",))
        return [Document.from_entity(row) for row in cursor.fetchall()]


def update_document_tasks(connection: sqlite3.Connection, document_id: int, tasks: str):
    with begin_transaction(connection) as cursor:
        cursor.execute("UPDATE documents SET tasks = ? WHERE id = ?", (tasks, document_id))
        connection.commit()


def create_task(connection: sqlite3.Connection, name: str):
    with begin_transaction(connection) as cursor:
        cursor.execute("INSERT OR IGNORE INTO tasks (name) VALUES (?)", (name,))
        connection.commit()
        return cursor.lastrowid


def find_all_tasks(connection: sqlite3.Connection) -> list[Task]:
    with begin_transaction(connection) as cursor:
        cursor.execute("SELECT * FROM tasks")
        return [Task.from_entity(row) for row in cursor.fetchall()]

def find_all_tags(connection: sqlite3.Connection) -> list[Tag]:
    with begin_transaction(connection) as cursor:
        cursor.execute("SELECT * FROM tags")
        return [Tag.from_entity(row) for row in cursor.fetchall()]
