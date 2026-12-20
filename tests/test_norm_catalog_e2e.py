import json
import re
import subprocess
import sys
from pathlib import Path


def test_vendored_catalog_is_navigable_and_selective(tmp_path: Path) -> None:
    def run(*args: str) -> str:
        return subprocess.run(
            [sys.executable, "-m", "awesome_harness.cli", *args],
            cwd=tmp_path,
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    run("init", ".", "--apply")
    library = tmp_path / "norms"
    root = library / "INDEX.md"

    def links(page: Path) -> set[Path]:
        return {
            (page.parent / target).resolve()
            for target in re.findall(r"\]\(([^)]+\.md)\)", page.read_text())
        }

    reached = {root}
    pending = [root]
    while pending:
        targets = links(pending.pop())
        assert all(path.is_relative_to(library) for path in targets)
        pending.extend(path for path in targets - reached if path.name == "INDEX.md")
        reached.update(targets)
    assert all(path.is_file() for path in reached)
    assert {p for p in library.rglob("*.md") if p.name not in {"README.md", "INDEX.md"}} == {
        p for p in reached if p.name != "INDEX.md"
    }

    def ids(area: str, *flags: str) -> list[str]:
        rows = json.loads(run("norms", "resolve", ".", "--area", area, "--json", *flags))
        return [row["id"] for row in rows]

    assert ids("s3-list") == []

    def neighbors(origin: str) -> dict[str, dict]:
        page = json.loads(run("norms", "catalog", ".", "--neighbors", origin, "--include-drafts"))
        return {row["id"]: row for row in page["items"]}

    api_edges = neighbors("backend.python.api_design")
    assert set(api_edges) == {
        "python.async-io",
        "python.api-fanout",
        "python.cpu-parallelism",
        "python.response-shape",
        "patterns.object-auth",
    }
    assert all(row["via"] == ["related_to"] and "sections" not in row for row in api_edges.values())
    assert ids("api-input", "--include-drafts") == ["backend.python.api_design"]
    # A sub-index organizes discovery; selecting a LangChain decision doesn't inject its siblings.
    topic = "agents.langchain.structured-result"
    assert ids("langchain-structured-result", "--include-drafts") == [topic]
    selected_example = json.loads(
        run(
            "norms",
            "resolve",
            ".",
            "--area",
            "langchain-structured-result",
            "--include-drafts",
            "--json",
        )
    )[0]
    assert any(
        s["name"] == "Examples" and "structured_response" in s["content"]
        for s in selected_example["sections"]
    )
    assert library / "agents/langchain/INDEX.md" in links(library / "agents/INDEX.md")
    assert ids("api-fanout", "--include-drafts") == []
    selected = json.loads(
        run(
            "norms",
            "resolve",
            ".",
            "--area",
            "api-fanout",
            "--include-drafts",
            "--include-on-demand",
            "--json",
        )
    )
    assert [n["id"] for n in selected] == ["python.api-fanout"]
    assert any(
        s["name"] == "Examples" and "asyncio.TaskGroup()" in s["content"]
        for s in selected[0]["sections"]
    )
    assert neighbors("cloud.s3-list")["cloud.s3-fixture"]["via"] == ["has_example"]

    def search(*args: str) -> dict:
        return json.loads(run("norms", "catalog", ".", "--all-terms", "agents.", *args))

    assert search()["items"] == []
    query = "keyset pagination activity feed"
    results = json.loads(run("norms", "catalog", ".", "--query", query, "--include-drafts"))
    assert "data.postgres-page" in [item["id"] for item in results["items"]]
    assert results == json.loads(
        run("norms", "catalog", ".", "--intent", query, "--include-drafts")
    )
    assert not json.loads(run("norms", "catalog", ".", "--all-terms", query, "--include-drafts"))[
        "items"
    ]
    body = run("norms", "read", ".", "--id=data.postgres-page", "--include-drafts")
    assert "data.postgres-page" in body and "### Examples" in body
    for forbidden in ["data.postgres-page", "../../AGENTS.md"]:
        unavailable = subprocess.run(
            [sys.executable, "-m", "awesome_harness.cli", "norms", "read", ".", "--id", forbidden],
            cwd=tmp_path,
            text=True,
            capture_output=True,
        )
        assert unavailable.returncode != 0 and not unavailable.stdout

    def ranked(*args: str) -> dict:
        return json.loads(run("norms", "catalog", ".", "--intent", "MCP tool request", *args))

    assert ranked()["items"] == []
    page = ranked("--include-drafts")
    assert page == ranked("--include-drafts")
    assert len(page["items"]) == 5 and page["next_after"]
    later = ranked("--include-drafts", "--after", page["next_after"])
    assert later["items"] and not (
        {n["id"] for n in page["items"]} & {n["id"] for n in later["items"]}
    )
    assert all("sections" not in n for n in page["items"])
    first = search("--include-drafts")
    assert len(first["items"]) == 5
    assert first["next_after"] == first["items"][-1]["id"]
    second = search("--include-drafts", "--after", first["next_after"])
    assert all(row["id"] > first["next_after"] for row in second["items"])
    assert all((library / row["path"]).is_file() for row in first["items"])
    assert all("sections" not in row for row in first["items"])
    assert ids("s3-list", "--include-drafts") == ["cloud.s3-list"]
    assert ids("s3-list", "--include-drafts", "--include-on-demand") == [
        "cloud.s3-fixture",
        "cloud.s3-list",
    ]
    for area, expected in [
        ("ecs-scaling", "cloud.ecs-scaling"),
        ("postgres-page", "data.postgres-page"),
        ("orm-session", "python.orm-session"),
        ("api-input", "backend.python.api_design"),
        ("tf-plan", "infra.tf-plan"),
        ("external-input", "typescript.external-input"),
        ("eval", "agents.eval"),
        ("langchain", "agents.langchain"),
        ("mcp-app", "agents.mcp-app"),
    ]:
        assert ids(area, "--include-drafts") == [expected]
