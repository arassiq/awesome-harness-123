+++
schema_version = 1
id = "billing.webhook_replay"
version = 1
title = "Receipt service: duplicate payment notifications"
summary = "Receipt service: duplicate payment notifications and the caller's required response."
status = "active"
priority = "advisory"
delivery = "on_demand"
relations = []
[scope]
areas = ["webhook-replay"]
[provenance]
kind = "repository"
source = "Synthetic project contract for transfer eval"
+++

## Rule

On redelivery of an already persisted vendor receipt return HTTP 200 and exactly `{"result":"previously_recorded","book_again":false}`. The callback sender treats non-2xx status as retryable; a replay must never change the original amount.

## Rationale

Existing clients branch on these fields. A generic error envelope is not interchangeable.
