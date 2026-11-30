import os
from collections.abc import Iterator

import pytest
from playwright.sync_api import Page


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


@pytest.fixture
def app_page(page: Page, base_url: str) -> Iterator[Page]:
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(base_url, wait_until="domcontentloaded")
    yield page
    assert not errors, f"Uncaught browser errors: {errors}"
