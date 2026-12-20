+++
schema_version = 1
id = "typescript.stale-response"
version = 1
title = "Ignore stale responses after navigation"
summary = "An earlier request can finish last and overwrite the current screen."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "typescript.promise" }]

[scope]
areas = ["stale-response"]

[provenance]
kind = "upstream"
source = "https://react.dev/reference/react/useEffect"
+++

## Rule

When a React effect loads a view by ID, prevent an old request from changing state after cleanup. Prefer the framework loader when it already owns cancellation and caching.

## Rationale

An earlier request can finish last and overwrite the current screen.

## Examples

```tsx
useEffect(() => {
  let current = true;
  load(id).then(
    value => { if (current) setValue(value); },
    error => { if (current) setError(error); }
  );
  return () => { current = false; };
}, [id]);
```

## Failure modes

Here load is a stable imported function. Resolve request B before A; verify the screen keeps B. Ignoring a result does not cancel network I/O.
