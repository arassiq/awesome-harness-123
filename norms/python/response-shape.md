+++
schema_version = 1
id = "python.response-shape"
version = 1
title = "Use an explicit public response schema"
summary = "Adding a private storage field can accidentally change an API if every stored field is returned."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "backend.python.api_design" }]

[scope]
areas = ["response-shape"]

[provenance]
kind = "upstream"
source = "https://fastapi.tiangolo.com/tutorial/response-model/"
+++

## Rule

Declare the response fields the caller may see; do not expose an ORM or storage object just because its fields serialize. Continue enforcing object-level authorization.

## Rationale

Adding a private storage field can accidentally change an API if every stored field is returned.

## Examples

```python
class PublicUser(BaseModel):
    id: int
    display_name: str

@app.get("/me", response_model=PublicUser)
async def me(user=Depends(current_user)):
    return user
```

## Failure modes

FastAPI fragment with an authenticated dependency. Add a private field to the fixture user and assert it is absent from the actual HTTP response.
