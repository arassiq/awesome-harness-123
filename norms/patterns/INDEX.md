# patterns: lookup by decision

Draft preview: pass the indicated selector to `--area`; recipes also need `--include-on-demand`.

- [Define a bounded API continuation contract](api-page.md) · `api-page`
- [Keep cached reads scoped and coherent](cache.md) · `cache`
- [Own retries at one boundary](retry.md) · `retry`
- [Test ambiguous write completion](retry-fixture.md) · `retry` · optional recipe
- [Sample a bounded full-jitter retry delay](retry-jitter.md) · `retry-jitter` · optional recipe
- [Set cache policy at the HTTP boundary](http-cache.md) · `http-cache`
- [Propagate trace context across asynchronous boundaries](trace-context.md) · `trace-context`
- [Page for sustained user-visible error-budget burn](slo-alert.md) · `slo-alert`
- [Authorize access to the specific resource](object-auth.md) · `object-auth`
- [Preserve deployed client contracts](api-compatibility.md) · `api-compatibility`
- [Compare a release cohort with a representative control](canary.md) · `canary`
- [Prevent silent lost updates at the API boundary](conditional-update.md) · `conditional-update`
