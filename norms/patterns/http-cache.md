+++
schema_version = 1
id = "patterns.http-cache"
version = 1
title = "Set cache policy at the HTTP boundary"
summary = "An application cache key does not govern what an intermediary may store."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "patterns.cache" }]

[scope]
areas = ["http-cache"]

[provenance]
kind = "upstream"
source = "https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control"
+++

## Rule

Decide explicitly whether a response may be stored by a browser or shared cache. For sensitive responses that must not be stored, use no-store; private alone still permits private-cache storage.

## Rationale

An application cache key does not govern what an intermediary may store.

## Examples

```http
Cache-Control: no-store
```

## Failure modes

Test the authenticated route and cacheable public assets separately. Do not apply this header globally or assume it purges previously stored responses.
