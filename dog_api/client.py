"""Thin client for TheDogAPI (https://docs.thedogapi.com).

Methods return the raw `requests.Response`, so tests can check status codes and bodies of both
successful and negative calls. The client only knows *how* to call the API; tests decide what is correct.
"""
from __future__ import annotations

from pathlib import Path
from urllib.parse import urljoin

import requests

from dog_api import config

MIME_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".gif": "image/gif"}


class DogApiClient:
    def __init__(self, api_key: str | None = config.API_KEY, base_url: str = config.BASE_URL,
                 timeout: float = config.TIMEOUT):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        if api_key:
            self.session.headers["x-api-key"] = api_key

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        return self.session.request(method, urljoin(self.base_url, path), timeout=self.timeout, **kwargs)

    # --- images ---
    def search_images(self, **params) -> requests.Response:
        """GET /images/search: random public images, filtered by optional query parameters."""
        return self._request("GET", "images/search", params=params)

    def my_images(self, **params) -> requests.Response:
        """GET /images: images uploaded with this API key."""
        return self._request("GET", "images", params=params)

    def get_image(self, image_id: str) -> requests.Response:
        return self._request("GET", f"images/{image_id}")

    def upload_image(self, file_path: Path, sub_id: str | None = None,
                     breed_ids: str | None = None) -> requests.Response:
        """POST /images/upload as multipart/form-data. The file is closed after the request."""
        data = {key: value for key, value in {"sub_id": sub_id, "breed_ids": breed_ids}.items() if value}
        mime = MIME_TYPES.get(file_path.suffix.lower(), "application/octet-stream")
        with file_path.open("rb") as file:
            return self._request("POST", "images/upload", data=data, files={"file": (file_path.name, file, mime)})

    def add_breed_to_image(self, image_id: str, breed_id: int) -> requests.Response:
        return self._request("POST", f"images/{image_id}/breeds", json={"breed_id": breed_id})

    def delete_image(self, image_id: str) -> requests.Response:
        return self._request("DELETE", f"images/{image_id}")

    # --- breeds ---
    def breeds(self, **params) -> requests.Response:
        return self._request("GET", "breeds", params=params)

    def close(self) -> None:
        self.session.close()
