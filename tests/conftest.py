"""Fixtures shared by every test layer (unit, api, e2e)."""

import os
from pathlib import Path

import pytest

from apps.menu.seed import seed_menu

# Playwright's sync API runs an event loop in the test thread, which makes Django think
# database calls happen in async code. Safe to allow in tests only (API and browser tests).
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

TESTS_DIR = Path(__file__).parent
LAYER_MARKERS = {"unit": pytest.mark.unit, "api": pytest.mark.api, "e2e": pytest.mark.e2e}


def pytest_collection_modifyitems(items):
    """Tag every test with its layer from its folder, so `-m unit|api|e2e` works without decorators."""
    for item in items:
        layer = Path(item.path).relative_to(TESTS_DIR).parts[0]
        if layer in LAYER_MARKERS:
            item.add_marker(LAYER_MARKERS[layer])


@pytest.fixture
def menu(db):
    """The starter menu in the test database (for in-process unit tests)."""
    seed_menu()


@pytest.fixture
def live_menu(transactional_db):
    """The starter menu, committed so the live test server (API and browser tests) can see it.

    `transactional_db` empties the tables again after each test, so every test starts clean.
    """
    seed_menu()


@pytest.fixture
def instant_prep(settings):
    """Coffee is ready immediately (no waiting in tests)."""
    settings.COFFEE_PREP_SECONDS = 0
