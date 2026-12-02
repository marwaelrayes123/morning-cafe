"""One error format for every API error:

{"error": {"code": "...", "message": "...", "fields": {...}}}
"""

from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


class InvalidOrderError(APIException):
    """The selection breaks a menu rule (e.g. milk on an espresso, or no size)."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "invalid_order"
    default_detail = "This order is not valid."


def api_exception_handler(exc: Exception, context: dict[str, object]) -> Response | None:
    """DRF exception handler (settings.REST_FRAMEWORK["EXCEPTION_HANDLER"])."""
    response = exception_handler(exc, context)
    if response is None:
        return None  # not an API error: let Django show a 500

    if isinstance(exc, ValidationError):
        code, message, fields = "invalid_input", "Some fields are not valid.", response.data
    else:
        detail = response.data.get("detail", "") if isinstance(response.data, dict) else ""
        code, message, fields = getattr(detail, "code", "error"), str(detail), {}

    response.data = {"error": {"code": code, "message": message, "fields": fields}}
    return response
