from dataclasses import dataclass, field, fields
import datetime
import pathlib
import sqlite3
from typing import Literal, Optional, TypedDict

__all__ = [
    "DEFAULT_TASK_NAMES",
    "OfficeDocument",
    "DocumentEntity",
    "TaskEntity",
    "TagEntity",
    "Document",
    "Task",
    "Tag",
]


DEFAULT_TASK_NAMES = [
    "1. 취약점 관리 현황 점검",
    "2. 미확인 자산 식별",
    "3. 사이버 공격",
    "4. 백업 및 복구 전략",
    "5. 침해사고 대응 매뉴얼",
]


class OfficeDocument(TypedDict):
    FilePath: pathlib.Path
    FileName: str
    Type: Literal["word", "excel", "ppt"]
    Content: str


class DocumentEntity(TypedDict):
    id: int
    file_path: str
    file_name: str
    type: Literal["word", "excel", "ppt"]
    content: str
    tags: str
    tasks: str
    created_at: datetime.datetime
    updated_at: datetime.datetime


class TaskEntity(TypedDict):
    id: int
    name: str


class TagEntity(TypedDict):
    id: int
    name: str


@dataclass
class Document:
    id: int
    file_path: pathlib.Path
    file_name: str
    type: Literal["word", "excel", "ppt"]
    content: str
    memo: Optional[str]
    created_at: datetime.datetime
    updated_at: datetime.datetime

    tasks: list['Task'] = field(default_factory=list)
    tags: list['Tag'] = field(default_factory=list)

    @classmethod
    def from_entity(cls, entity: DocumentEntity):
        return cls(
            id=entity[0],
            file_path=entity[1],
            file_name=entity[2],
            type=entity[3],
            content=entity[4],
            memo=entity[5],
            tasks=entity[6].split(",") if entity[6] else [],
            tags=entity[7].split(",") if entity[7] else [],
            created_at=entity[8],
            updated_at=entity[9],
        )


@dataclass
class Task:
    id: int
    name: str

    @classmethod
    def from_entity(cls, entity: TaskEntity):
        return cls(
            id=entity[0],
            name=entity[1],
        )

@dataclass
class Tag:
    id: int
    name: str

    @classmethod
    def from_entity(cls, entity: TagEntity):
        return cls(
            id=entity[0],
            name=entity[1],
        )
