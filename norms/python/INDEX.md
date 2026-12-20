# python: lookup by decision

Draft preview: pass the indicated selector to `--area`; recipes also need `--include-on-demand`.

- [Exercise FastAPI lifespan in async tests](../backend/python/testing.md) · `api-test`
- [Give concurrent work its own AsyncSession](orm-session.md) · `orm-session`
- [Keep blocking I/O off the event loop](async-io.md) · `async-io`
- [Make ORM reads explicit at serialization](orm-loading.md) · `orm-loading`
- [Own async task lifetimes](../backend/python/background-jobs.md) · `async-tasks`
- [Review data preservation in migrations](alembic.md) · `alembic`
- [Validate incoming API data](../backend/python/api-design.md) · `api-input`
- [Overlap two independent API reads](api-fanout.md) · `api-fanout` · optional recipe
- [Move CPU-bound Python work out of the request loop](cpu-parallelism.md) · `cpu-parallelism` · optional recipe
- [Reuse an outbound HTTP client](http-client.md) · `http-client` · optional recipe
- [Give one layer ownership of a database transaction](txn-owner.md) · `txn-owner`
- [Use an explicit public response schema](response-shape.md) · `response-shape`
- [Distinguish HTTP phase timeouts from a request deadline](http-deadline.md) · `http-deadline`
