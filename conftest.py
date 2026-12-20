"""Shared fixtures: API clients and test images that clean up after themselves."""
from pathlib import Path

import pytest

from dog_api import DogApiClient, config

TEST_FILES = Path(__file__).parent / "test_files"


def pytest_collection_modifyitems(items):
    """Tests marked `auth` need a personal API key; without one they are skipped, not failed."""
    if config.API_KEY:
        return
    skip = pytest.mark.skip(reason="set DOG_API_KEY to run tests that need an API key")
    for item in items:
        if "auth" in item.keywords:
            item.add_marker(skip)


@pytest.fixture
def api():
    """Client with the API key from DOG_API_KEY."""
    client = DogApiClient()
    yield client
    client.close()


@pytest.fixture
def anonymous_api():
    """Client without an API key, for public endpoints and negative auth checks."""
    client = DogApiClient(api_key=None)
    yield client
    client.close()


@pytest.fixture
def test_file():
    """Returns the path of a file from test_files/ by name."""
    return lambda name: TEST_FILES / name


@pytest.fixture
def uploaded_image(api, test_file):
    """Uploads an image and deletes it after the test, so test runs do not fill the account."""
    response = api.upload_image(test_file("pome.png"), sub_id="pytest")
    assert response.status_code == 201, f"upload failed: {response.status_code} {response.text}"
    image = response.json()
    yield image
    api.delete_image(image["id"])
