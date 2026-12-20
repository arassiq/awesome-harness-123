# Norm lookup

- [Cloud](cloud/INDEX.md): IAM, ECS, RDS, S3, SQS, LocalStack
- [Infrastructure](infra/INDEX.md): Terraform, OpenTofu
- [Data](data/INDEX.md): PostgreSQL, connection pools
- [Python](python/INDEX.md): async, FastAPI, SQLAlchemy, migrations
- [TypeScript](typescript/INDEX.md): input and promise boundaries
- [Patterns](patterns/INDEX.md): caching, pagination, retries
- [Agents](agents/INDEX.md): evals, harnesses, LangChain, MCP
- [Architecture](architecture/project-structure.md): module boundaries (active advisory)

Preview drafts in an initialized target: `harness norms resolve . --area ecs-scaling --include-drafts`.
Unsure of selector? `harness norms catalog . --query pagination --include-drafts` returns up to
five handles; read the named file under the norm root or pass back `--after` for the next page.
Both keywords and sentences use partial-match BM25. In OpenCode use `norms_search`, then
`norms_read` on one returned ID. Ranked hits are suggestions, not selected policy.
For optional linked examples: `harness norms catalog . --neighbors backend.python.api_design --include-drafts`.
