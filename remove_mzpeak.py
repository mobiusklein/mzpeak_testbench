#!/usr/bin/env python3

import os
import sys
from pathlib import Path

import click

def run_on_files(root: Path) -> int:
    files = sorted(root.rglob("*.mzpeak"))
    if not files:
        print(f"No .mzpeak files found under '{root}'", file=sys.stderr)
        return 1
    failures = 0
    for f in files:
        print(f"Removing \"{f}\"")
        try:
            os.unlink(f)
        except OSError as e:
            print(e)
            failures += 1
    return failures

@click.command()
@click.argument("root_dir", type=click.Path(path_type=Path, exists=True, dir_okay=True, file_okay=False), default=Path('pwiz_mzml'))
def main(root_dir: Path):
    '''Clean up converted files.'''
    if not root_dir.is_dir():
        print(f"Error: '{root_dir}' is not a directory", file=sys.stderr)
        sys.exit(1)

    failures = run_on_files(root_dir)
    sys.exit(min(failures, 1))

if __name__ == '__main__':
    main.main()