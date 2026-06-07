from rest_framework.response import Response


def api_response(data=None, message="Tamam", status_code=200, errors=None):
    return Response(
        {"success": errors is None, "message": message, "data": data or {}, "errors": errors or {}},
        status=status_code,
    )
