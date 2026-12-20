"""GET /breeds: list of breeds with pagination. The API requires a key for this endpoint."""
import pytest
from jsonschema import validate

from schemas.image_schemas import BREED_LIST

pytestmark = pytest.mark.auth


@pytest.mark.parametrize("limit", [3, 5, 10])
def test_breeds_limit_is_respected(api, limit):
    """The number of breeds in the response equals the requested limit."""
    response = api.breeds(limit=limit, page=0)

    assert response.status_code == 200, response.text
    breeds = response.json()
    validate(instance=breeds, schema=BREED_LIST)
    assert len(breeds) == limit


def test_breeds_pages_do_not_overlap(api):
    """Page 0 and page 1 return different breeds."""
    first = {breed["id"] for breed in api.breeds(limit=5, page=0).json()}
    second = {breed["id"] for breed in api.breeds(limit=5, page=1).json()}

    assert first and second
    assert not first & second, f"the same breeds on two pages: {first & second}"
