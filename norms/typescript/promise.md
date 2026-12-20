+++
schema_version = 1
id = "typescript.promise"
version = 2
title = "Own asynchronous failures"
summary = "A handler can acknowledge success before the underlying operation fails."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["promise"]

[provenance]
kind = "upstream"
source = "https://typescript-eslint.io/rules/no-floating-promises/"
+++

## Rule

Await or return a promise when its result or failure belongs to the caller. Intentionally detached work needs an owner and error handling; void alone is not handling rejection.

## Rationale

A handler can acknowledge success before the underlying operation fails.

## Examples

If a handler promises durability, use `await store.save(order)` before returning success. `void store.save(order)` discards the promise; it is not a durable background queue.

## Failure modes

Force rejection and assert the caller or designated background observer receives the failure.
