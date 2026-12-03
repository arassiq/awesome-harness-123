"""Bounded, strict ingestion of worker-controlled report files (not claim verification)."""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any

REPORT_FILE_LIMIT = 16384


class ReportError(ValueError):
    """The worker's report cannot be safely ingested."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ReportError("worker report contains duplicate JSON keys")
        result[key] = value
    return result


def _reject_constant(value: str) -> Any:
    raise ReportError("worker report contains a nonstandard JSON constant")


def read_report(path: Path) -> Any:
    """Walk without symlinks, pin directory descriptors, and read one bounded regular file.

    This is a POSIX reader, not an OS sandbox. Writable hard links and concurrent
    regular-file mutation still require a separate filesystem authority boundary.
    """
    if not path.is_absolute() or ".." in path.parts:
        raise ReportError("worker report requires an absolute non-traversing path")
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY"):
        raise ReportError("safe worker report reading is unsupported on this platform")
    directory_fd = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in path.parts[1:-1]:
            next_fd = os.open(
                component,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                dir_fd=directory_fd,
            )
            os.close(directory_fd)
            directory_fd = next_fd
        report_fd = os.open(
            path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory_fd
        )
        with os.fdopen(report_fd, "rb") as report:
            info = os.fstat(report.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise ReportError("worker report must be a regular file")
            if info.st_size > REPORT_FILE_LIMIT:
                raise ReportError("worker report file exceeds 16 KiB input bound")
            payload = report.read(REPORT_FILE_LIMIT + 1)
            if len(payload) > REPORT_FILE_LIMIT:
                raise ReportError("worker report file exceeds 16 KiB input bound")
    finally:
        os.close(directory_fd)
    try:
        return json.loads(
            payload.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except (UnicodeError, json.JSONDecodeError, RecursionError) as failure:
        raise ReportError(
            "worker report must be valid UTF-8 JSON within parser limits"
        ) from failure
