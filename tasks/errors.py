from rest_framework.response import Response
from rest_framework.views import exception_handler


def error_response(code, message, details, status):
    body = {
        "error": {
            "code": code,
            "message": message,
            "details": details,
        }
    }
    return Response(body, status=status)


def serializer_errors_to_details(errors):
    details = []
    for field, messages in errors.items():
        for message in messages:
            details.append({"field": field, "issue": str(message)})
    return details


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    codes = {
        400: "BAD_REQUEST",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
    }
    code = codes.get(response.status_code, "ERROR")

    message = "Request failed"
    if isinstance(response.data, dict) and 'detail' in response.data:
        message = str(response.data['detail'])

    return error_response(code, message, [], response.status_code)