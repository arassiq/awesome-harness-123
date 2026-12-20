# Agent-oriented norm sources: shortlist and gaps

Checked: 2026-12-08. Research only; nothing installed or promoted to canonical policy.

## Finding

Use a curated combination of vendor skills, upstream semantic documentation, and reviewed
project-specific decisions. No inspected pack establishes reliable end-to-end coverage of Python
async APIs, SQLAlchemy/Alembic, general TypeScript, Terraform/OpenTofu and caching together.
Publisher credibility is not evidence that a pack improves our GLM/OpenCode task results.

## Agent-written content

### HashiCorp agent-skills

[Repository](https://github.com/hashicorp/agent-skills),
[catalog](https://github.com/hashicorp/agent-skills/blob/main/SKILLS.md),
[Terraform style skill](https://github.com/hashicorp/agent-skills/blob/main/plugins/terraform/skills/terraform-style-guide/SKILL.md).

Vendor-authored Terraform/Packer material, with lifecycle states and product-specific skills.
Best Terraform candidate inspected; not a Python/TS/SQLAlchemy baseline. Terraform instructions
and provider/HCP workflows are not proof of OpenTofu compatibility. Version examples and operational
commands need target-specific review. No controlled improvement on our tasks established.

### Vercel agent-skills

[Repository](https://github.com/vercel-labs/agent-skills),
[React skill](https://github.com/vercel-labs/agent-skills/blob/main/skills/react-best-practices/SKILL.md).

Vendor-authored React/Next.js performance guidance: waterfalls, data fetching and request/cache
patterns. Useful individual rule files and impact labels. Not general TypeScript backend policy,
Python, Terraform or SQLAlchemy guidance. Adapt framework/version-specific advice rather than
importing its whole compiled guide. MIT is declared in the inspected skill.

### Redis agent-skills

[Repository](https://github.com/redis/agent-skills),
[official usage documentation](https://redis.io/docs/latest/develop/setup/build-with-an-agent/).

Vendor-authored Redis guidance on key design, TTL/memory, connections, pooling, pipelining and
client-side caching. Useful caching specialization for apps implemented in Python or TypeScript,
not a general language/style or SQLAlchemy baseline. Semantic caching is a separate LLM-response
topic, not a universal replacement for exact application caches. No local outcome evidence yet.

### Trail of Bits modern-python

[Skill](https://github.com/trailofbits/skills/blob/main/plugins/modern-python/skills/modern-python/SKILL.md),
[repository](https://github.com/trailofbits/skills).

Identifiable security-engineering publisher; strong candidate for project tooling and hygiene.
Not a complete async API/ORM/migration curriculum. Opinionated recommendations include moving
from mypy to ty and other tooling substitutions; do not silently impose these on this repo.
The repository identifies CC-BY-SA-4.0 licensing: check the pinned file's applicable terms and
attribution requirements before copying/adapting material. Repository-wide security bug examples
do not establish modern-python coding-worker gains.

### bm629 agent-skills: SQLAlchemy and Alembic

[SQLAlchemy](https://github.com/bm629/agent-skills/blob/main/skills/sqlalchemy/SKILL.md),
[Alembic](https://github.com/bm629/agent-skills/blob/main/skills/alembic/SKILL.md).

Community-authored, not SQLAlchemy/Alembic-maintainer policy. Direct library-specific coverage:
typed SQLAlchemy 2.x, transactions and multi-dialect considerations, with a separate migration
skill. Both inspected files are sync-first with limited async notes. Candidate examples only;
multi-dialect portability and async behavior require upstream checks and executable fixtures.
Self-declared review metadata does not substitute for independent evaluation.

### GitHub awesome-copilot

[Repository](https://github.com/github/awesome-copilot),
[instruction catalog](https://github.com/github/awesome-copilot/blob/main/docs/README.instructions.md),
[Terraform example](https://github.com/github/awesome-copilot/blob/main/instructions/terraform.instructions.md).

GitHub-hosted community contributions, not uniform vendor policy. Catalog includes TS/framework,
Python-related and Terraform instructions; individual coverage varies. Broad discovery pool,
not a ready-to-adopt coherent stack standard. The inspected Terraform file claims environment
variables keep sensitive values out of state; do not adopt that blanket claim. State handling
depends on what providers/resources persist, not merely how input reaches the process.
See [Terraform sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)
and [OpenTofu state guidance](https://opentofu.org/docs/language/state/sensitive-data/).

## Semantic references needed to validate/adapt the agent packs

- [Python asyncio tasks](https://docs.python.org/3/library/asyncio-task.html): cancellation cleanup
  and structured concurrency. Pin target Python version; rolling docs contain newer APIs.
- [FastAPI concurrency](https://fastapi.tiangolo.com/async/): sync/async boundaries; do not adopt
  an indiscriminate async-everywhere rule.
- [SQLAlchemy async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html): distinct
  AsyncSession per concurrent task and avoiding implicit I/O.
- [SQLAlchemy sessions](https://docs.sqlalchemy.org/en/20/orm/session_basics.html): transaction
  ownership and context-manager lifecycle.
- [Official async ORM example](https://docs.sqlalchemy.org/en/20/_modules/examples/asyncio/async_orm.html):
  focused reference implementation, not an entire application architecture.
- [Alembic autogenerate](https://alembic.sqlalchemy.org/en/latest/autogenerate.html): generated
  revisions are candidates requiring review; schema checks share detection limitations.
- [FastAPI async tests](https://fastapi.tiangolo.com/advanced/async-tests/): async HTTP testing
  and explicit lifespan handling when needed. In-process ASGI tests are not deployed network E2E.
- [PEP 8](https://peps.python.org/pep-0008/) and
  [Google Python style](https://google.github.io/styleguide/pyguide.html): readable code references,
  not authority to copy every house-style/tooling choice.
- [pytest integration practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html)
  and [Ruff ASYNC251](https://docs.astral.sh/ruff/rules/blocking-sleep-in-async-function/):
  executable checks can support selected norms, but do not establish all behavioral properties.
- [typescript-eslint no-floating-promises](https://typescript-eslint.io/rules/no-floating-promises/):
  a concrete TS async check; supplement framework skills with language/runtime-specific standards.

## Outcome evidence versus popularity

[Vercel's Next.js documentation-delivery eval](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)
reports 53% baseline, 53% default skill, 79% explicitly prompted skill, and 100% with a compressed
8 KB docs index in AGENTS.md. It reports no skill invocation in 56% of default-skill cases.
This is a vendor-authored result on its particular Next.js API tasks, not independent replication,
not proof the React performance skill pack produces these gains, and not a general advantage
of large always-loaded instructions. It motivates a versioned discoverable index and delivery checks.

No inspected source demonstrates reliable GLM execution across our entire stack. Do not use stars,
download counts, publisher reputation or a self-described reviewed flag as an accuracy metric.

## Recommendation and handoff

Start with HashiCorp for Terraform, Vercel for React/Next.js, Redis for cache-specific rules,
and selected Trail of Bits Python guidance. Derive async ORM/migration rules primarily from upstream
docs, using community agent examples only after review. General TS backend/API guidance is still
an explicit coverage gap, not automatically supplied by React guidance.

See `../design/norm-baseline-authoring.md` for the proposed chunking/selection plan. Next step is
source/version/license review and a small draft norm slice, not bulk installation or activation.
