from __future__ import annotations

import pytest

from infinity_army_tools_python.errors import AtomicWriteError
from infinity_army_tools_python.json_io import read_json, write_json_atomic


def test_atomic_json_write_round_trips(tmp_path) -> None:
    path = tmp_path / "data.json"
    write_json_atomic(path, {"hello": "world"}, pretty=True)

    assert read_json(path) == {"hello": "world"}


def test_failed_atomic_json_write_preserves_existing_file(tmp_path) -> None:
    path = tmp_path / "data.json"
    write_json_atomic(path, {"old": True})

    with pytest.raises(AtomicWriteError):
        write_json_atomic(path, {"bad": object()})

    assert read_json(path) == {"old": True}
