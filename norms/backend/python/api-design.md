+++
schema_version = 1
id = "backend.python.api_design"
version = 4
title = "Validate incoming API data"
summary = "A value can parse successfully while being unauthorized or outside the business contract."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "python.async-io" }]

[scope]
areas = ["api-input"]

[provenance]
kind = "upstream"
source = "https://docs.pydantic.dev/latest/concepts/models/"
+++

## Rule

Define the input model at the API boundary. Choose coercion, extra-field handling and field constraints according to the API contract, not framework defaults by accident. Keep authorization distinct from parsing.

## Rationale

A value can parse successfully while being unauthorized or outside the business contract.

## Examples

For a strict positive quantity in Pydantic v2, `quantity: Annotated[int, Field(strict=True, gt=0)]` rejects both `0` and the string `"3"`. Use coercive parsing instead if numeric strings are part of the published contract.

## Failure modes

Submit a malformed value and a coercible borderline value through the public endpoint; assert documented responses and no unintended write.
