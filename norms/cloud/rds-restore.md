+++
schema_version = 1
id = "cloud.rds-restore"
version = 1
title = "Verify RDS recovery with a restore"
summary = "A configured backup does not prove the application can reconnect or the recovery point meets the business requirement."
status = "draft"
priority = "advisory"
delivery = "scoped"
relations = []

[scope]
areas = ["rds-restore"]

[provenance]
kind = "upstream"
source = "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_BestPractices.html"
+++

## Rule

Match backup retention and recovery procedures to the stated recovery objectives. In an authorized isolated environment restore a selected recovery point, connect using the intended role and verify a known application record.

## Rationale

A configured backup does not prove the application can reconnect or the recovery point meets the business requirement.

## Failure modes

Record restored data age and elapsed time to usable service; never point a restore drill at the live writer.
