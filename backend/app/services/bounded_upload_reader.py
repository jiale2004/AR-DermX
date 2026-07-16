"""Bounded streaming readers for scan image request bodies."""

from __future__ import annotations

from fastapi import HTTPException, Request, UploadFile, status

_READ_CHUNK_BYTES = 64 * 1024


class BoundedUploadReader:
    """Read scan bytes while enforcing an exact configured byte ceiling."""

    @classmethod
    async def read_upload(cls, upload: UploadFile, max_bytes: int) -> bytes:
        if upload.size is not None and upload.size > max_bytes:
            cls._raise_too_large(max_bytes)

        payload = bytearray()
        while chunk := await upload.read(_READ_CHUNK_BYTES):
            payload.extend(chunk)
            if len(payload) > max_bytes:
                cls._raise_too_large(max_bytes)
        return bytes(payload)

    @classmethod
    async def read_request(cls, request: Request, max_bytes: int) -> bytes:
        payload = bytearray()
        async for chunk in request.stream():
            payload.extend(chunk)
            if len(payload) > max_bytes:
                cls._raise_too_large(max_bytes)
        return bytes(payload)

    @staticmethod
    def _raise_too_large(max_bytes: int) -> None:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Scan image exceeds the maximum upload size of {max_bytes} bytes.",
        )
