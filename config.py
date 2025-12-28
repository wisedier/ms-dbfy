import pathlib


BASE_DIR = pathlib.Path(__file__).parent


class Settings:
    PROJECT_ROOT: pathlib.Path = BASE_DIR
    STATIC_DIR: pathlib.Path = BASE_DIR / "static"
    TEMPLATES_DIR: pathlib.Path = BASE_DIR / "templates"
    DATA_DIR: pathlib.Path = BASE_DIR / "data"
    DB_FILE: pathlib.Path = DATA_DIR / "db.sqlite3"
    DB_SCHEMA_FILE: pathlib.Path = DATA_DIR / "schema.sql"
    OFFICE_DOCUMENTS_JSON_FILE: pathlib.Path = DATA_DIR / "output.json"


    def __post_init__(self):
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
