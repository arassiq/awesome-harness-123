"""Public client checks on isolated PostgreSQL and SQS, not mocks."""

import json
import os
import subprocess


def compose(*args: str) -> str:
    result = subprocess.run(
        [
            "docker",
            "compose",
            "--project-name",
            os.environ["HARNESS_COMPOSE_PROJECT"],
            "--file",
            os.environ["HARNESS_COMPOSE_FILE"],
            *args,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_postgres_round_trip() -> None:
    sql = (
        "CREATE TABLE notes(body text); INSERT INTO notes VALUES ('queue study'); "
        "SELECT body FROM notes;"
    )
    output = compose(
        "exec", "-T", "postgres", "psql", "-U", "harness", "-d", "harness", "-Atc", sql
    )
    assert "queue study" in output


def test_sqs_round_trip() -> None:
    created = json.loads(
        compose(
            "exec", "-T", "localstack", "awslocal", "sqs", "create-queue", "--queue-name", "notes"
        )
    )
    url = created["QueueUrl"]
    compose(
        "exec",
        "-T",
        "localstack",
        "awslocal",
        "sqs",
        "send-message",
        "--queue-url",
        url,
        "--message-body",
        "queue study",
    )
    received = json.loads(
        compose(
            "exec", "-T", "localstack", "awslocal", "sqs", "receive-message", "--queue-url", url
        )
    )
    assert received["Messages"][0]["Body"] == "queue study"
