"""Register the `assistant` marker on all tests in this package."""

from pathlib import Path

import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Tag assistant app tests for `pytest -m assistant`."""
    package_root = Path(__file__).resolve().parent
    for item in items:
        try:
            item.path.relative_to(package_root)
        except ValueError:
            continue
        item.add_marker(pytest.mark.assistant)
