"""Controles HTTP e logs da demonstração."""
import logging
from base64 import b64decode
from hmac import compare_digest
from time import perf_counter

from fastapi import HTTPException, Request
from starlette.datastructures import MutableHeaders

LOG = logging.getLogger("uvicorn.error.shima")


class RequestPolicy:
    def __init__(self, app, origin, credentials, body_limit, error_page):
        self.app = app
        self.origin = origin
        self.credentials = credentials
        self.body_limit = body_limit
        self.error_page = error_page

    def authorized(self, request):
        scheme, _, token = request.headers.get("authorization", "").partition(" ")
        if scheme.lower() != "basic":
            return False
        try:
            return compare_digest(b64decode(token, validate=True), self.credentials)
        except ValueError:
            return False

    def rejection(self, request):
        probe = request.method == "GET" and request.scope["path"] == "/health"
        if self.credentials and not probe and not self.authorized(request):
            response = self.error_page(request, 401, "Informe a credencial da demonstração.")
            response.headers["WWW-Authenticate"] = 'Basic realm="Shima Demo", charset="UTF-8"'
            return response
        if request.method != "POST":
            return None
        origin = request.headers.get("origin")
        expected = self.origin or f"{request.url.scheme}://{request.url.netloc}"
        if ((origin or self.origin) and origin != expected
                or request.headers.get("sec-fetch-site") == "cross-site"):
            return self.error_page(request, 403, "Envie o formulário pela aplicação.")
        length = request.headers.get("content-length", "0")
        if (not length.isascii() or not length.isdecimal()
                or len(length) > 20 or int(length) > self.body_limit):
            return self.error_page(request, 413, "O corpo da solicitação excede o limite permitido.")
        return None

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request = Request(scope)
        started = perf_counter()
        received = 0

        async def bounded_receive():
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > self.body_limit:
                raise HTTPException(413, "O corpo da solicitação excede o limite permitido.")
            return message

        async def secured_send(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Cache-Control"] = "no-store"
                headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; form-action 'self'"
                headers["Referrer-Policy"] = "strict-origin"
                route = getattr(scope.get("route"), "path", "-")
                LOG.info("%s %s status=%d duration_ms=%.1f", request.method, route,
                         message["status"], (perf_counter() - started) * 1000)
            await send(message)

        response = self.rejection(request)
        if response is not None:
            await response(scope, receive, secured_send)
            return
        await self.app(scope, bounded_receive, secured_send)
