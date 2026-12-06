"""One place for error handlers. Every error uses the same JSON shape."""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def _error(status, message, headers=None):
    return JSONResponse(status_code=status, content={"success": False, "data": None, "error": message}, headers=headers)


def register_exception_handlers(app: FastAPI):
    # Starlette's class also covers unknown routes (404) and wrong methods (405).
    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        return _error(exc.status_code, str(exc.detail), getattr(exc, "headers", None))

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request: Request, exc: RequestValidationError):
        parts = []
        for e in exc.errors():
            field = ".".join(str(p) for p in e["loc"] if p != "body")
            msg = e["msg"].replace("Value error, ", "")
            parts.append(f"{field}: {msg}" if field else msg)
        return _error(400, "; ".join(parts) or "Invalid request")

    @app.exception_handler(Exception)
    async def unexpected(request: Request, exc: Exception):
        logging.error("Unexpected error", exc_info=exc)
        return _error(500, "Server error")
