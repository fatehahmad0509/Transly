"""
Request body size limit middleware (pure ASGI).

Rejects oversized bodies before FastAPI parses/spools the multipart form
and before authentication runs, so unauthenticated clients cannot fill the
disk or memory by streaming huge uploads. Both a declared Content-Length
and an undeclared (chunked) body are enforced.
"""

import json

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.constants.errors import ErrorCode
from app.core.config import settings

_MB = 1024 * 1024
# Multipart framing + the other form fields add a little on top of the file.
_MULTIPART_OVERHEAD = _MB


class _BodyTooLarge(Exception):
    pass


def _limit_for(path: str) -> int:
    if path == "/translate/image":
        return settings.MAX_UPLOAD_SIZE_MB * _MB + _MULTIPART_OVERHEAD
    if path == "/translate/video":
        return settings.MAX_VIDEO_UPLOAD_SIZE_MB * _MB + _MULTIPART_OVERHEAD
    # Every other endpoint only takes small JSON bodies.
    return 64 * 1024


class RequestSizeLimitMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        limit = _limit_for(scope["path"])

        for name, value in scope["headers"]:
            if name == b"content-length":
                try:
                    declared = int(value)
                except ValueError:
                    declared = limit + 1
                if declared > limit:
                    await self._reject(send)
                    return
                break

        received = 0
        too_large = False
        rejected = False

        async def limited_receive() -> Message:
            nonlocal received, too_large
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > limit:
                    too_large = True
                    raise _BodyTooLarge
            return message

        async def guarded_send(message: Message) -> None:
            # FastAPI/Starlette swallow the exception raised while reading the
            # body and turn it into a generic 400. Once the limit was hit, any
            # response the app tries to send is replaced by one clean 413.
            nonlocal rejected
            if too_large:
                if not rejected:
                    rejected = True
                    await self._reject(send)
                return
            await send(message)

        try:
            await self.app(scope, limited_receive, guarded_send)
        except _BodyTooLarge:
            pass
        if too_large and not rejected:
            await self._reject(send)

    @staticmethod
    async def _reject(send: Send) -> None:
        body = json.dumps(
            {
                "success": False,
                "message": "Request body is too large",
                "error": {"code": ErrorCode.PAYLOAD_TOO_LARGE, "details": None},
            }
        ).encode()
        await send(
            {
                "type": "http.response.start",
                "status": 413,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                    (b"connection", b"close"),
                ],
            }
        )
        await send({"type": "http.response.body", "body": body})
