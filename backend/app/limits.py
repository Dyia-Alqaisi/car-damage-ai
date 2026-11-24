from tempfile import SpooledTemporaryFile

from starlette.responses import JSONResponse


class UploadBodyLimit:
    """Bound actual streamed bytes before multipart parsing (even without length)."""
    def __init__(self, app, max_bytes: int):
        self.app, self.max_bytes = app, max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        with SpooledTemporaryFile(max_size=1024 * 1024) as body:
            size = 0
            while True:
                event = await receive()
                if event["type"] == "http.disconnect":
                    return
                chunk = event.get("body", b"")
                size += len(chunk)
                if size > self.max_bytes:
                    return await JSONResponse({"detail": "Upload exceeds total request limit"}, status_code=413)(scope, receive, send)
                body.write(chunk)
                if not event.get("more_body", False):
                    break
            body.seek(0)

            async def replay():
                chunk = body.read(65536)
                return {"type": "http.request", "body": chunk, "more_body": body.tell() < size}

            await self.app(scope, replay, send)
