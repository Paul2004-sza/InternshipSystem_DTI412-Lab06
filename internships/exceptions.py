"""Centralised API error handling.

Every error returned by the API has the same JSON shape, so clients (React,
mobile apps, webhooks) only need ONE error parser:

    {
      "error": {
        "status_code": 400,
        "code": "validation_error",
        "message": "Invalid input. Please correct the highlighted fields.",
        "details": {"end_date": ["End date must be later than start date."]}
      }
    }

``details`` is only present for validation errors.
"""
import logging

from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.views import set_rollback

logger = logging.getLogger(__name__)

# HTTP status -> stable, machine-readable error code
ERROR_CODES = {
    status.HTTP_400_BAD_REQUEST: "bad_request",
    status.HTTP_401_UNAUTHORIZED: "not_authenticated",
    status.HTTP_403_FORBIDDEN: "permission_denied",
    status.HTTP_404_NOT_FOUND: "not_found",
    status.HTTP_405_METHOD_NOT_ALLOWED: "method_not_allowed",
    status.HTTP_406_NOT_ACCEPTABLE: "not_acceptable",
    status.HTTP_409_CONFLICT: "conflict",
    status.HTTP_415_UNSUPPORTED_MEDIA_TYPE: "unsupported_media_type",
    status.HTTP_429_TOO_MANY_REQUESTS: "throttled",
}

VALIDATION_MESSAGE = "Invalid input. Please correct the highlighted fields."


def build_error_response(status_code, code, message, details=None, headers=None):
    """Create a Response using the project-wide error envelope."""
    body = {"status_code": status_code, "code": code, "message": message}
    if details is not None:
        body["details"] = details
    return Response({"error": body}, status=status_code, headers=headers)


def api_exception_handler(exc, context):
    """DRF EXCEPTION_HANDLER: wraps every error in the standard envelope."""
    response = drf_exception_handler(exc, context)

    # 1) Errors DRF already understands (validation, 404, 403, 405, parse...)
    if response is not None:
        if isinstance(exc, ValidationError):
            return build_error_response(
                response.status_code,
                "validation_error",
                VALIDATION_MESSAGE,
                details=response.data,
                headers=dict(response.items()),
            )
        message = response.data.get("detail", "Request failed.") if isinstance(response.data, dict) else str(response.data)
        code = ERROR_CODES.get(response.status_code, "error")
        return build_error_response(
            response.status_code, code, str(message), headers=dict(response.items())
        )

    # 2) Database constraint problems -> 409 Conflict (not a crash)
    if isinstance(exc, IntegrityError):
        set_rollback()
        logger.warning("Integrity error in %s: %s", _view_name(context), exc)
        return build_error_response(
            status.HTTP_409_CONFLICT,
            "conflict",
            "The request conflicts with existing data.",
        )

    # 3) Anything else is a bug: log the traceback, hide internals from clients
    set_rollback()
    logger.error("Unhandled exception in %s", _view_name(context), exc_info=exc)
    return build_error_response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "server_error",
        "An unexpected error occurred. Please try again later.",
    )


def _view_name(context):
    view = context.get("view") if context else None
    return view.__class__.__name__ if view else "unknown view"
