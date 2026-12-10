"""Durable draft revisions and undo history."""

import sqlite3
from collections.abc import Callable
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from uuid import uuid4

from .models import ArmyList, Record


class SavedList(Record):
    id: str
    name: str
    army_id: int
    revision: int
    snapshot_revision: str
    created_at: str
    modified_at: str
    can_undo: bool
    can_redo: bool


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class DraftStore:
    def __init__(self, path: str | Path):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.connection.row_factory = sqlite3.Row
        self.lock = RLock()
        self.connection.executescript("""
            PRAGMA foreign_keys = ON;
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS lists (
                id TEXT PRIMARY KEY, draft TEXT NOT NULL, created_at TEXT NOT NULL, modified_at TEXT NOT NULL,
                position INTEGER NOT NULL DEFAULT 0, tip INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS versions (
                list_id TEXT NOT NULL REFERENCES lists(id) ON DELETE CASCADE,
                position INTEGER NOT NULL, draft TEXT NOT NULL, PRIMARY KEY (list_id, position)
            );
        """)

    def close(self):
        with self.lock:
            self.connection.close()

    @contextmanager
    def transaction(self):
        with self.lock:
            self.connection.execute("BEGIN IMMEDIATE")
            try:
                yield
            except BaseException:
                self.connection.rollback()
                raise
            else:
                self.connection.commit()

    def row(self, id_: str):
        row = self.connection.execute("SELECT * FROM lists WHERE id = ?", (id_,)).fetchone()
        if row is None:
            raise KeyError(id_)
        return row

    @staticmethod
    def describe(row, draft: ArmyList) -> SavedList:
        return SavedList(id=row["id"], name=draft.name, army_id=draft.army_id, revision=draft.revision,
                         snapshot_revision=draft.snapshot_revision, created_at=row["created_at"],
                         modified_at=row["modified_at"], can_undo=row["position"] > 0,
                         can_redo=row["tip"] > row["position"])

    def read(self, id_: str) -> tuple[ArmyList, SavedList]:
        with self.lock:
            row = self.row(id_)
            draft = ArmyList.model_validate_json(row["draft"])
            return draft, self.describe(row, draft)

    def all(self) -> list[SavedList]:
        with self.lock:
            return [self.describe(row, ArmyList.model_validate_json(row["draft"]))
                    for row in self.connection.execute("SELECT * FROM lists ORDER BY modified_at DESC, id")]

    def add(self, draft: ArmyList) -> str:
        id_ = str(uuid4())
        payload = draft.model_dump_json()
        stamp = now()
        with self.transaction():
            self.connection.execute("INSERT INTO lists(id,draft,created_at,modified_at) VALUES(?,?,?,?)",
                                    (id_, payload, stamp, stamp))
            self.connection.execute("INSERT INTO versions VALUES(?,?,?)", (id_, 0, payload))
        return id_

    def checked(self, id_: str, expected: int):
        row = self.row(id_)
        draft = ArmyList.model_validate_json(row["draft"])
        if draft.revision != expected:
            raise ValueError("The draft has changed. Reload it and preview again.")
        return row, draft

    def change(self, id_: str, expected: int, transform: Callable[[ArmyList], tuple[ArmyList, object]]):
        with self.transaction():
            row, before = self.checked(id_, expected)
            after, result = transform(before)
            position = row["position"] + 1
            payload = after.model_dump_json()
            self.connection.execute("DELETE FROM versions WHERE list_id = ? AND position >= ?", (id_, position))
            self.connection.execute("INSERT INTO versions VALUES(?,?,?)", (id_, position, payload))
            self.connection.execute("UPDATE lists SET draft=?, modified_at=?, position=?, tip=? WHERE id=?",
                                    (payload, now(), position, position, id_))
        return result

    def navigate(self, id_: str, expected: int, direction: int):
        with self.transaction():
            row, current = self.checked(id_, expected)
            position = row["position"] + direction
            if not 0 <= position <= row["tip"]:
                raise ValueError("No further history in that direction.")
            saved = self.connection.execute("SELECT draft FROM versions WHERE list_id=? AND position=?",
                                            (id_, position)).fetchone()
            restored = ArmyList.model_validate_json(saved["draft"]).model_copy(update={"revision": current.revision + 1})
            self.connection.execute("UPDATE lists SET draft=?, modified_at=?, position=? WHERE id=?",
                                    (restored.model_dump_json(), now(), position, id_))

    def delete(self, id_: str, expected: int):
        with self.transaction():
            self.checked(id_, expected)
            self.connection.execute("DELETE FROM lists WHERE id=?", (id_,))
