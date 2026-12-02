"""CafeApiClient: the one place that knows how to talk to the Morning Cafe REST API.

Tests call business-named methods (`client.quote(...)`) and get the raw Playwright
`APIResponse` back, so each test decides what to assert (status code, JSON body).
Base URL, API prefix, headers and timeout are set here only.
"""

from playwright.sync_api import APIRequestContext, APIResponse

API_PREFIX = "/api/v1"


class CafeApiClient:
    def __init__(self, request: APIRequestContext) -> None:
        self._request = request

    # --- Menu ------------------------------------------------------------------

    def list_coffees(self) -> APIResponse:
        return self._get("/coffees/")

    def get_coffee(self, slug: str) -> APIResponse:
        return self._get(f"/coffees/{slug}/")

    def get_options(self) -> APIResponse:
        return self._get("/options/")

    # --- Orders ----------------------------------------------------------------

    def quote(self, variant: str, size: str, milk: str = "", syrup: str = "") -> APIResponse:
        return self._post("/orders/quote/", _selection(variant, size, milk, syrup))

    def create_order(self, variant: str, size: str, milk: str = "", syrup: str = "") -> APIResponse:
        return self._post("/orders/", _selection(variant, size, milk, syrup))

    def get_order(self, number: str) -> APIResponse:
        return self._get(f"/orders/{number}/")

    def post_raw(self, path: str, body: dict) -> APIResponse:
        """Send any JSON body, for tests of invalid input."""
        return self._post(path, body)

    # --- Transport -------------------------------------------------------------

    def _get(self, path: str) -> APIResponse:
        return self._request.get(API_PREFIX + path)

    def _post(self, path: str, body: dict) -> APIResponse:
        return self._request.post(API_PREFIX + path, data=body)


def _selection(variant: str, size: str, milk: str, syrup: str) -> dict:
    body = {"variant": variant, "size": size}
    if milk:
        body["milk"] = milk
    if syrup:
        body["syrup"] = syrup
    return body
