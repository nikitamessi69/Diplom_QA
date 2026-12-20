"""JSON schemas of TheDogAPI responses, used with `jsonschema.validate`.

They check the fields the tests rely on. Extra fields are allowed inside nested objects,
because the API adds optional data (for example breed details) without notice.
"""

BREED = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string", "minLength": 1},
    },
    "required": ["id", "name"],
}

IMAGE = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "minLength": 1},
        "url": {"type": "string", "pattern": r"^https://"},
        "width": {"type": "integer", "minimum": 1},
        "height": {"type": "integer", "minimum": 1},
        "breeds": {"type": "array", "items": BREED},
    },
    "required": ["id", "url", "width", "height"],
}

IMAGE_LIST = {"type": "array", "items": IMAGE}

BREED_LIST = {"type": "array", "items": BREED}

UPLOADED_IMAGE = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "minLength": 1},
        "url": {"type": "string", "pattern": r"^https://"},
    },
    "required": ["id", "url"],
}
