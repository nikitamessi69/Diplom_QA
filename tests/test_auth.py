"""Endpoints that must not work without an API key. These tests need no key themselves."""


def test_my_images_require_api_key(anonymous_api):
    """Without x-api-key the list of own images is not available."""
    response = anonymous_api.my_images()

    assert response.status_code in (400, 401, 403), f"expected an auth error, got {response.status_code}"


def test_breeds_require_api_key(anonymous_api):
    response = anonymous_api.breeds(limit=3)

    assert response.status_code in (401, 403), f"expected 401/403, got {response.status_code}"
    assert "api key" in response.json()["message"].lower()


def test_upload_requires_api_key(anonymous_api, test_file):
    response = anonymous_api.upload_image(test_file("pome.png"))

    assert response.status_code in (401, 403), f"expected 401/403, got {response.status_code}"
