+++
schema_version = 1
id = "typescript.form-errors"
version = 1
title = "Associate validation feedback with the failed field"
summary = "A visual border does not tell keyboard or screen-reader users what needs correcting."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "typescript.external-input" }]

[scope]
areas = ["form-errors"]

[provenance]
kind = "upstream"
source = "https://www.w3.org/WAI/tutorials/forms/notifications/"
+++

## Rule

Show the specific correction in text and connect it to the invalid input. For multi-field failures also help users locate the first error; color alone is insufficient.

## Rationale

A visual border does not tell keyboard or screen-reader users what needs correcting.

## Examples

```html
<label for="email">Email</label>
<input id="email" aria-invalid="true" aria-describedby="email-error">
<p id="email-error">Enter an address with an @ sign.</p>
```

## Failure modes

Render invalid state only after validation. Submit by keyboard, verify the field has an accessible error description, then correct it and clear the error.
