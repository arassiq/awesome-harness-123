+++
schema_version = 1
id = "patterns.retry-jitter"
version = 1
title = "Sample a bounded full-jitter retry delay"
summary = "Random spacing avoids clients repeatedly colliding. Cap the window, not just the final sleep, and stop if there is insufficient deadline left for the next attempt."
status = "draft"
priority = "advisory"
delivery = "on_demand"
relations = [{ type = "example_of", target = "patterns.retry" }]

[scope]
areas = ["retry-jitter"]

[provenance]
kind = "upstream"
source = "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/"
+++

## Rule

After a retry has already been judged safe, sample a delay from a widening window capped by policy. Supply the initial delay, cap, clock and deadline policy from the caller. This helper only calculates a delay, not retry eligibility.

## Rationale

Random spacing avoids clients repeatedly colliding. Cap the window, not just the final sleep, and stop if there is insufficient deadline left for the next attempt.

## Examples

```python
def next_delay(window, cap, uniform):
    # Precondition: 0 < window <= cap; both use seconds.
    return uniform(0, window), min(cap, 2 * window)
```

## Failure modes

Inject a deterministic sampler; verify delay bounds, capped growth and that the caller does not retry a permanent error.
