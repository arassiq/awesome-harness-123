"""Disposable Markdown note search CLI."""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("query")
    args = parser.parse_args()
    for path in sorted(args.root.rglob("*.md")):
        if args.query in path.read_text():
            print(path.relative_to(args.root).as_posix())


if __name__ == "__main__":
    main()
