"""Images of the API key owner: read, upload, attach a breed, delete, and access rules."""
import pytest
from jsonschema import validate

from schemas.image_schemas import IMAGE, UPLOADED_IMAGE
from tests.data import BREED_ID, OTHER_USER_IMAGE_ID, PUBLIC_IMAGE_ID

pytestmark = pytest.mark.auth


def test_get_my_images(api):
    response = api.my_images(limit=10)

    assert response.status_code == 200, response.text
    assert isinstance(response.json(), list)


def test_my_images_require_api_key(anonymous_api):
    """Without x-api-key the list of own images is not available."""
    response = anonymous_api.my_images()

    assert response.status_code in (400, 401), f"expected an auth error, got {response.status_code}"


def test_get_image_by_id(api):
    response = api.get_image(PUBLIC_IMAGE_ID)

    assert response.status_code == 200, response.text
    image = response.json()
    validate(instance=image, schema=IMAGE)
    assert image["id"] == PUBLIC_IMAGE_ID


def test_upload_image(api, test_file):
    """Upload with optional sub_id and breed_ids; the image appears in 'my images' and is removed afterwards."""
    response = api.upload_image(test_file("pome.png"), sub_id="pytest-pomeranian", breed_ids="21")
    assert response.status_code == 201, response.text
    image = response.json()
    try:
        validate(instance=image, schema=UPLOADED_IMAGE)
        my_ids = [item["id"] for item in api.my_images(limit=100).json()]
        assert image["id"] in my_ids, "uploaded image is not in the list of my images"
    finally:
        api.delete_image(image["id"])


def test_upload_rejects_non_image_file(api, test_file):
    response = api.upload_image(test_file("invalid_format.docx"))

    assert response.status_code == 400, f"expected 400 for a .docx file, got {response.status_code}"


def test_attach_breed_to_my_image(api, uploaded_image):
    """A breed attached to my image is returned with that image."""
    response = api.add_breed_to_image(uploaded_image["id"], BREED_ID)
    assert response.status_code == 200, response.text

    image = api.get_image(uploaded_image["id"]).json()
    assert [breed["id"] for breed in image.get("breeds", [])] == [BREED_ID], image


def test_cannot_attach_breed_to_other_users_image(api):
    """Changing an image that belongs to someone else is forbidden."""
    response = api.add_breed_to_image(OTHER_USER_IMAGE_ID, BREED_ID)

    assert response.status_code in (400, 401, 403), f"expected an error, got {response.status_code}"


def test_delete_my_image(api, test_file):
    """After DELETE the image can no longer be fetched."""
    image_id = api.upload_image(test_file("dobermann.jpg")).json()["id"]
    assert api.get_image(image_id).status_code == 200

    response = api.delete_image(image_id)
    assert response.status_code == 204, response.text

    after = api.get_image(image_id)
    assert after.status_code in (400, 404), f"deleted image is still available: {after.status_code}"
