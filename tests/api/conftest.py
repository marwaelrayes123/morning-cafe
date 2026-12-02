"""API test fixtures: a fresh HTTP request context per test, pointed at the live test server."""

import pytest

from tests.api.client import CafeApiClient


@pytest.fixture
def api_request_context(playwright, live_server):
    """Playwright's HTTP client (no browser). Disposed after each test, so no cookies leak between tests."""
    context = playwright.request.new_context(
        base_url=live_server.url,
        extra_http_headers={"Accept": "application/json"},
        timeout=10_000,
    )
    yield context
    context.dispose()


@pytest.fixture
def api(api_request_context, live_menu) -> CafeApiClient:
    """The shared API client, with the starter menu loaded."""
    return CafeApiClient(api_request_context)
