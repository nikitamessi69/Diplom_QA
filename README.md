# REST API testing: TheDogAPI (Python, pytest, requests)

[![api-tests](https://github.com/maverickdevop/rest-api-testing-thedogapi/actions/workflows/api-tests.yml/badge.svg)](https://github.com/maverickdevop/rest-api-testing-thedogapi/actions/workflows/api-tests.yml)

Automated tests for the public REST API [TheDogAPI](https://docs.thedogapi.com):
image search, breeds, and the full lifecycle of user images (upload → attach a breed → read → delete),
plus access rules for requests with and without an API key.

## What is tested

| File | Endpoints | Checks |
|---|---|---|
| `tests/test_search.py` | `GET /images/search` | all optional parameters, JSON schema, filtering by format (jpg/png), `has_breeds` returns breed data |
| `tests/test_breeds.py` | `GET /breeds` | `limit` is respected (parametrized), pages do not overlap, JSON schema |
| `tests/test_my_images.py` | `GET /images`, `GET /images/{id}`, `POST /images/upload`, `POST /images/{id}/breeds`, `DELETE /images/{id}` | upload with optional fields, a non-image file is rejected, attaching a breed, someone else's image cannot be changed, a deleted image is gone |
| `tests/test_auth.py` | protected endpoints | requests without an API key are refused |

Positive and negative cases, parametrization, JSON Schema validation and CRUD chains are all covered.

## How it is built

- **API client** (`dog_api/client.py`) wraps `requests.Session` with the base URL, timeout and `x-api-key` header.
  It returns raw responses, so the same methods serve positive and negative tests. Files are uploaded as multipart and always closed.
- **Fixtures** (`conftest.py`): `api` (with a key), `anonymous_api` (without one), and `uploaded_image`, which uploads
  a test image and **deletes it after the test**, so runs do not leave garbage in the account.
- **JSON schemas** (`schemas/image_schemas.py`) for images, breeds and uploads, validated with `jsonschema`.
- **No secrets in the code.** The API key comes from the `DOG_API_KEY` environment variable or a local `.env` file.
  Tests marked `auth` are skipped with a clear reason when no key is set, so the public part can run anywhere.
- **Readable failures.** Assertions include the status code and the response body.
- **CI.** GitHub Actions runs the suite on every push and weekly (the API can change without notice) and uploads an HTML report.

## Project structure

```
dog_api/
  client.py            API client
  config.py            settings from environment / .env
schemas/
  image_schemas.py     JSON schemas of responses
tests/
  test_search.py       public image search
  test_breeds.py       breeds and pagination
  test_my_images.py    upload, breed, read, delete
  test_auth.py         access without an API key
  data.py              known IDs used by the tests
test_files/            images and an invalid file for upload tests
conftest.py            fixtures
```

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env          # then put your key from https://thedogapi.com into DOG_API_KEY

pytest                        # everything (tests that need a key are skipped without one)
pytest -m "not auth"          # only tests that need no key
pytest -m auth                # only tests that need a key
pytest --html=reports/report.html --self-contained-html
```

In CI the key is read from the `DOG_API_KEY` repository secret (Settings → Secrets and variables → Actions).

## Author

**Viacheslav Smirnov**, QA Automation Engineer.
[LinkedIn](https://www.linkedin.com/in/viacheslav-smirnov-qa/)
