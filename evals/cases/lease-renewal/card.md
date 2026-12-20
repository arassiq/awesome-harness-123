+++
schema_version = 1
id = "jobs.lease_refusal"
version = 1
title = "Job runner protocol for refused lease extensions"
summary = "Job runner protocol for refused lease extensions and the caller's required response."
status = "active"
priority = "advisory"
delivery = "on_demand"
relations = []
[scope]
areas = ["lease-renewal"]
[provenance]
kind = "repository"
source = "Synthetic project contract for transfer eval"
+++

## Rule

When renewal is refused, return status 423 and exactly `{"directive":"drop_local_lease","retry_here":false}`. The old owner must discard local work, not reacquire the job implicitly.

## Rationale

Existing clients branch on these fields. A generic error envelope is not interchangeable.
