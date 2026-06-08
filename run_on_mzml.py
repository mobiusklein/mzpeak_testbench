#!/usr/bin/env python3

import os
import subprocess
import sys
import json

from concurrent import futures

from datetime import datetime
from pathlib import Path

import click


def task(command: str, f: Path) -> tuple[subprocess.CompletedProcess, str, dict | None]:
    cmd = command.replace("{}", f'"{os.fspath(f)}"')
    failure = None
    print(f"+ {cmd}".encode('utf8'), flush=True)
    result = subprocess.run(cmd, shell=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
    if result.returncode != 0:
        print(f"  exit {result.returncode} for {f}", file=sys.stderr, flush=True)
        print(f"\tSTDOUT={result.stdout.decode()}")
        print(f"\tSTDERR={result.stderr.decode()}")
        failure = {
            "stderr": result.stderr.decode().replace("\r\n", "\n"),
            "stdout": result.stdout.decode().replace("\r\n", "\n"),
            "exitcode": result.returncode,
        }
    return result, str(f), failure

def run_on_files(root: Path, command: str, n_threads: int = 1) -> int:
    files = sorted(root.rglob("*.mzML"))
    if not files:
        print(f"No .mzML files found under '{root}'", file=sys.stderr)
        return {}
    failures = {}
    jobs = []
    with futures.ThreadPoolExecutor(n_threads) as executor:
        for f in files:
            jobs.append(executor.submit(task, command, f))
        for r in futures.as_completed(jobs):
            _proc, key, failed = r.result()
            if failed:
                failures[key] = failed
        # cmd = command.replace("{}", f'"{os.fspath(f)}"')
        # print(f"+ {cmd}".encode('utf8'), flush=True)
        # result = subprocess.run(cmd, shell=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
        # if result.returncode != 0:
        #     print(f"  exit {result.returncode}", file=sys.stderr, flush=True)
        #     print(f"\tSTDOUT={result.stdout.decode()}")
        #     print(f"\tSTDERR={result.stderr.decode()}")
        #     failures[str(f.relative_to(root))] = {
        #         "stderr": result.stderr.decode(),
        #         "stdout": result.stdout.decode(),
        #         "exitcode": result.returncode,
        #     }

    return failures

@click.command()
@click.argument("command")
@click.argument(
    "root_dir",
    type=click.Path(dir_okay=True, exists=True, path_type=Path),
    required=False,
    default=Path("pwiz_mzml"),
)
@click.option("-t", "--trace-file-path", type=click.Path(writable=True, file_okay=True, dir_okay=False, path_type=Path), required=False, default=None, help="A JSON file to store the outcomes of failed jobs")
def main(command: str, root_dir: Path = Path("pwiz_mzml"), trace_file_path: Path | None = None):
    """
    Run a shell command on each mzML file in ROOT_DIR, where the mzML file's path
    replaces the placeholder symbol `{}`.

    Example: python run_on_mzml.py "echo {}"
    """
    root = root_dir
    start = datetime.now()
    if not root.is_dir():
        print(f"Error: '{root}' is not a directory", file=sys.stderr)
        sys.exit(1)

    failures = run_on_files(root, command, 4)
    if trace_file_path:
        print(f"Writing error log traces to {trace_file_path}")
        json.dump(failures, trace_file_path.open('wt'), indent=2, sort_keys=True)
    end = datetime.now()
    print(f"{end - start} elapsed")
    sys.exit(min(len(failures), 1))


if __name__ == "__main__":
    main.main()
