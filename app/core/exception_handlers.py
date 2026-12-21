import logging
import re

import pyodbc
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError


logger = logging.getLogger(__name__)
DUPLICATE_CODE_MESSAGE = "이미 등록된 코드입니다."

BUSINESS_ERROR_PATTERN = re.compile(
    r"\[SQL Server\](?P<message>.*?)\s+\((?P<error_number>5\d{4})\)",
    re.DOTALL,
)
SENSITIVE_ERROR_MARKERS = (
    "select ",
    "insert ",
    "update ",
    "delete ",
    "exec ",
    "driver=",
    "server=",
    "connection string",
    "traceback",
    "sqlalchemy",
    "pyodbc",
)
SYSTEM_ERROR_MESSAGE = "요청 처리 중 오류가 발생했습니다."


def extract_business_error_message(exc: Exception) -> str | None:
    source = exc.orig if isinstance(exc, DBAPIError) else exc

    for arg in getattr(source, "args", ()):
        if not isinstance(arg, str):
            continue

        match = BUSINESS_ERROR_PATTERN.search(arg)
        if not match:
            continue

        message = match.group("message").strip()
        normalized_message = message.lower()

        if not message or len(message) > 500:
            return None

        if any(marker in normalized_message for marker in SENSITIVE_ERROR_MARKERS):
            return None

        return message

    return None


def _get_sqlstate(exc: Exception) -> str | None:
    source = exc.orig if isinstance(exc, DBAPIError) else exc
    args = getattr(source, "args", ())
    return args[0] if args and isinstance(args[0], str) else None


async def database_exception_handler(
    request: Request,
    exc: DBAPIError | pyodbc.Error,
) -> JSONResponse:
    business_message = extract_business_error_message(exc)

    logger.error(
        "Database error: method=%s path=%s error_type=%s sqlstate=%s business_error=%s",
        request.method,
        request.url.path,
        type(exc).__name__,
        _get_sqlstate(exc),
        business_message is not None,
    )

    if business_message:
        return JSONResponse(
            status_code=(
                status.HTTP_409_CONFLICT
                if business_message == DUPLICATE_CODE_MESSAGE
                else status.HTTP_400_BAD_REQUEST
            ),
            content={"detail": business_message},
        )

    return JSONResponse(
        status_code=500,
        content={"detail": SYSTEM_ERROR_MESSAGE},
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.error(
        "Unhandled error: method=%s path=%s error_type=%s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )

    return JSONResponse(
        status_code=500,
        content={"detail": SYSTEM_ERROR_MESSAGE},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DBAPIError, database_exception_handler)
    app.add_exception_handler(pyodbc.Error, database_exception_handler)
    app.add_exception_handler(Exception, unexpected_exception_handler)
