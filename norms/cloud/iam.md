+++
schema_version = 1
id = "cloud.iam"
version = 1
title = "Task identity"
summary = "Long-lived keys and shared broad roles expand the consequences of an application mistake."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["iam"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html"
+++

## Rule

Use a workload role scoped to the actions and resources the task uses. Separate application permissions from those needed to start the container; do not fix an access error by granting account-wide access.

## Rationale

Long-lived keys and shared broad roles expand the consequences of an application mistake.

## Failure modes

Exercise an allowed operation and a deliberately out-of-scope resource in an authorized test environment.
