import os
from pathlib import Path

import pytest

from backend.import_data import PROJECT, build_snapshot


@pytest.fixture(scope="session")
def snapshot():
    cache = Path(os.environ.get("INFINITY_LIST_BUILDER_CACHE", PROJECT / ".source-cache"))
    return build_snapshot(PROJECT.parent, cache)
