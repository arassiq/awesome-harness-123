+++
schema_version = 1
id = "typescript.render-recovery"
version = 1
title = "Contain render failures at a useful UI boundary"
summary = "React error boundaries catch descendant render failures; they do not turn every rejected fetch or event-handler exception into a fallback."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = [{ type = "related_to", target = "typescript.stale-response" }]

[scope]
areas = ["render-recovery"]

[provenance]
kind = "upstream"
source = "https://react.dev/reference/react/Component"
+++

## Rule

Wrap a failure-prone view in an error boundary whose fallback leaves the surrounding application usable. Handle event-handler and asynchronous request errors at their own boundaries.

## Rationale

React error boundaries catch descendant render failures; they do not turn every rejected fetch or event-handler exception into a fallback.

## Examples

```tsx
<Navigation />
<ReportErrorBoundary>
  <ReportPanel report={report} />
</ReportErrorBoundary>
```

## Failure modes

ReportErrorBoundary is an application component. Make ReportPanel throw during render; verify navigation still works. Separately simulate a rejected fetch and verify its explicit recovery UI.
