#!/usr/bin/env python3

import os
import subprocess
import sys
import json

from pathlib import Path

import click

def run_on_files(root: Path, command: str) -> int:
    files = sorted(root.rglob("*.mzML"))
    if not files:
        print(f"No .mzML files found under '{root}'", file=sys.stderr)
        return 1

    failures = {}
    for f in files:
        cmd = command.replace("{}", f'"{os.fspath(f)}"')
        print(f"+ {cmd}".encode('utf8'), flush=True)
        result = subprocess.run(cmd, shell=True)
        if result.returncode != 0:
            print(f"  exit {result.returncode}", file=sys.stderr, flush=True)
            failures[f] = {'stderr': result.stderr, 'stdout': result.stdout, 'exitcode': result.returncode}

    return failures

@click.command()
@click.argument("command")
@click.argument(
    "root_dir",
    type=click.Path(dir_okay=True, exists=True, path_type=Path),
    required=False,
    default=Path("pwiz_mzml"),
)
def main(command: str, root_dir: Path | None = Path("pwiz_mzml")):
    """
    Run a shell command on each mzML file in ROOT_DIR, where the mzML file's path
    replaces the placeholder symbol `{}`.

    Example: python run_on_mzml.py "echo {}"
    """
    root = root_dir

    if not root.is_dir():
        print(f"Error: '{root}' is not a directory", file=sys.stderr)
        sys.exit(1)

    failures = run_on_files(root, command)
    sys.exit(min(len(failures), 1))


if __name__ == "__main__":
    main.main()
