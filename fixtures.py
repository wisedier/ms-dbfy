import json
import sqlite3

from config import settings
from database import init_db
from repository import create_task
from schema import DEFAULT_TASK_NAMES, OfficeDocument


def run():
    connection = init_db(settings.DB_FILE, settings.DB_SCHEMA_FILE)
    sync_office_documents(connection)
    create_default_tasks(connection)
    connection.close()


def sync_office_documents(connection: sqlite3.Connection):
    cursor = connection.cursor()
    cursor.execute("SELECT file_path FROM documents")
    results = cursor.fetchall()
    existing_document_paths = {row[0] for row in results}

    documents = load_office_documents_json()
    count = 0
    for document in documents:
        if document["FilePath"] in existing_document_paths:
            continue

        cursor.execute(
            "INSERT INTO documents (file_path, file_name, type, content) VALUES (?, ?, ?, ?)",
            (document["FilePath"], document["FileName"], document["Type"], document["Content"]),
        )
        connection.commit()
        count += 1
    
    if count:
        print(f"Synced {count} new office documents")



def create_default_tasks(connection: sqlite3.Connection):
    for task_name in DEFAULT_TASK_NAMES:
        task_id = create_task(connection, task_name)
        if task_id is None:
            raise RuntimeError(f"Failed to create default task: {task_name}")
        print(f"Default task created: {task_name}")


def load_office_documents_json() -> list[OfficeDocument]:
    if not settings.OFFICE_DOCUMENTS_JSON_FILE.exists():
        raise FileNotFoundError((
            f"Office documents JSON file not found: {settings.OFFICE_DOCUMENTS_JSON_FILE}. "
            "Please run the parser.ps1 script to generate the file."
        ))

    with settings.OFFICE_DOCUMENTS_JSON_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

if __name__ == "__main__":
    run()
