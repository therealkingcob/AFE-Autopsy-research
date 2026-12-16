"""Check a release tree for per-record data and common credential patterns."""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import subprocess
import zipfile
from collections.abc import Callable, Iterable
from pathlib import Path

FORBIDDEN_SUFFIXES = {".npz", ".npy", ".pt", ".pth", ".ckpt", ".dat", ".hea", ".pkl", ".pickle"}
ID_KEYS = {
    "record_ids",
    "patient_ids",
    "ecg_ids",
    "record_ids_test_order",
    "patient_ids_test_order",
}
CSV_ID_COLUMNS = {"record_id", "patient_id", "ecg_id", "subject_id"}
CREDENTIALS = re.compile(
    rb"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}"
    rb"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
)


def _id_lists(value: object, location: str = "") -> Iterable[str]:
    if isinstance(value, dict):
        for key, item in value.items():
            path = f"{location}.{key}" if location else key
            if key.lower() in ID_KEYS and isinstance(item, (list, dict)):
                yield path
            yield from _id_lists(item, path)
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, (dict, list)):
                yield from _id_lists(item, f"{location}[]")


def audit(names: Iterable[str], read: Callable[[str], bytes]) -> list[str]:
    """Return violations found in a tracked tree or a ZIP snapshot."""
    errors = []
    for name in names:
        path = Path(name)
        suffix = path.suffix.lower()
        if suffix in FORBIDDEN_SUFFIXES or name.startswith(("data/raw/", "outputs/")):
            errors.append(f"{name}: per-record or generated data")
            continue
        if suffix not in {
            ".json",
            ".csv",
            ".py",
            ".md",
            ".yaml",
            ".yml",
            ".txt",
            ".log",
            ".html",
            ".cff",
        }:
            continue
        contents = read(name)
        if CREDENTIALS.search(contents):
            errors.append(f"{name}: credential pattern")
        if suffix == ".json":
            for key in _id_lists(json.loads(contents)):
                errors.append(f"{name}: ID list at {key}")
        elif suffix == ".csv":
            header = next(csv.reader(io.StringIO(contents.decode("utf-8-sig"))), [])
            if CSV_ID_COLUMNS.intersection(column.lower() for column in header):
                errors.append(f"{name}: per-record CSV")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.archive:
        with zipfile.ZipFile(args.archive) as archive:
            errors = audit((n for n in archive.namelist() if not n.endswith("/")), archive.read)
    else:
        tracked = subprocess.check_output(["git", "ls-files", "-z"]).decode("utf-8").split("\0")
        errors = audit((n for n in tracked if n), lambda name: Path(name).read_bytes())
    if errors:
        raise SystemExit("\n".join(errors))
    print("Release tree passed the per-record data and credential checks.")


if __name__ == "__main__":
    main()
