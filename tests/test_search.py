"""GET /images/search: public image search with filters."""
import pytest
from jsonschema import validate

from schemas.image_schemas import IMAGE_LIST


def test_search_with_all_optional_parameters(anonymous_api):
    """Search accepts every optional parameter and returns images in the documented shape."""
    response = anonymous_api.search_images(size="med", mime_types="jpg", format="json", order="RANDOM",
                                           has_breeds=1, limit=10, page=0)

    assert response.status_code == 200, response.text
    images = response.json()
    validate(instance=images, schema=IMAGE_LIST)
    assert images, "search returned no images"


@pytest.mark.parametrize("mime_type, extensions", [("jpg", (".jpg", ".jpeg")), ("png", (".png",))])
def test_search_filters_by_image_format(anonymous_api, mime_type, extensions):
    """mime_types filter returns only images of that format (checked by the file extension in the URL)."""
    response = anonymous_api.search_images(mime_types=mime_type, limit=10)

    assert response.status_code == 200, response.text
    wrong = [image["url"] for image in response.json() if not image["url"].lower().endswith(extensions)]
    assert not wrong, f"images that are not {mime_type}: {wrong}"


@pytest.mark.auth
def test_search_with_has_breeds_returns_breed_data(api):
    """has_breeds=1 returns only images with breed data (the API includes breed data only for requests with a key)."""
    response = api.search_images(has_breeds=1, limit=5)

    assert response.status_code == 200, response.text
    without_breeds = [image["id"] for image in response.json() if not image.get("breeds")]
    assert not without_breeds, f"images without breed data: {without_breeds}"
