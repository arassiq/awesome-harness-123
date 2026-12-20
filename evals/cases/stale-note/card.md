+++
schema_version = 1
id = "notes.edit_conflict"
version = 1
title = "Notes API: stale editor response"
summary = "Public conflict envelope when an older tab tries to save over a newer edit."
status = "active"
priority = "advisory"
delivery = "on_demand"
relations = [{type = "related_to", target = "patterns.conditional-update"}]
[scope]
areas = ["notes"]
[provenance]
kind = "repository"
source = "Synthetic notes-service contract for a development eval"
+++

## Rule

For an existing note in the authorized team, reject a stale editor revision without changing
the stored note. This service returns HTTP 409 with the exact JSON body
`{"code":"note_edit_superseded","action":"reload_then_merge"}`. Do not echo either note body.

## Rationale

The offline editor branches on those fields. This endpoint takes a revision in its payload;
it does not use an HTTP If-Match header.
