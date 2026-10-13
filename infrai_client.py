"""Small typed HTTP client for the image endpoints used by the example."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Mapping


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"Infrai request rejected: {code}")
        self.code, self.detail, self.status = code, detail, status


@dataclass(frozen=True)
class ImageRef:
    id: str


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def _request(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        for attempt in range(4):
            request = urllib.request.Request(
                self.base_url + path,
                data=body,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    status, raw, headers = response.status, response.read(), response.headers
            except urllib.error.HTTPError as exc:
                status, raw, headers = exc.code, exc.read(), exc.headers
            except urllib.error.URLError as exc:
                if attempt == 3:
                    raise RuntimeError(f"transport error: {exc.reason}") from exc
                time.sleep(2**attempt)
                continue
            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            if status == 429:
                delay = headers.get("Retry-After")
                time.sleep(float(delay) if delay else 2**attempt)
                continue
            if status >= 500:
                if attempt == 3:
                    raise RuntimeError(f"service status {status}")
                time.sleep(2**attempt)
                continue
            return envelope
        raise RuntimeError("request retries exhausted")

    def upload(self, content: bytes, filename: str) -> ImageRef:
        # The upload endpoint accepts the file bytes as a JSON string for this compact example.
        env = self._request("/v1/image/upload", {"file": content.decode("latin1"), "filename": filename})
        return ImageRef(str(env["data"]["id"]))

    def smart_crop(self, image: ImageRef, aspect: str) -> ImageRef:
        env = self._request("/v1/image/smart_crop", {"image": image.id, "aspect": aspect})
        return ImageRef(str(env["data"]["id"]))

    def compress(self, image: ImageRef, format: str = "webp") -> ImageRef:
        env = self._request("/v1/image/compress", {"image": image.id, "format": format})
        return ImageRef(str(env["data"]["id"]))
