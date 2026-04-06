from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return Response(
            {
                "error": {
                    "code": "SERVER_ERROR",
                    "message": "An unexpected error occurred.",
                    "details": None,
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    message = "Request failed."
    details = response.data

    if isinstance(response.data, dict):
        non_field_errors = response.data.get("detail") or response.data.get("non_field_errors")
        if non_field_errors:
            message = non_field_errors if isinstance(non_field_errors, str) else "Validation failed."
        else:
            message = "Validation failed."
    elif isinstance(response.data, list):
        message = "Validation failed."

    response.data = {
        "error": {
            "code": _status_to_code(response.status_code),
            "message": message,
            "details": details,
        }
    }
    return response


def _status_to_code(status_code: int) -> str:
    return {
        400: "VALIDATION_ERROR",
        401: "AUTHENTICATION_ERROR",
        403: "PERMISSION_DENIED",
        404: "NOT_FOUND",
        409: "CONFLICT",
    }.get(status_code, "REQUEST_ERROR")

