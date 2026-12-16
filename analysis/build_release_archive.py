"""Build a checked, versioned source snapshot without Git history."""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

from analysis.audit_release_tree import audit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", f"{args.ref}^{{commit}}"], text=True
    ).strip()
    if args.output.exists() or args.output.with_suffix(args.output.suffix + ".sha256").exists():
        parser.error("output or checksum already exists")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
        staged = Path(directory) / "snapshot.zip"
        with staged.open("wb") as stream:
            subprocess.run(["git", "archive", "--format=zip", commit], stdout=stream, check=True)
        with zipfile.ZipFile(staged) as archive:
            errors = audit((n for n in archive.namelist() if not n.endswith("/")), archive.read)
        if errors:
            raise ValueError("\n".join(errors))
        digest = hashlib.sha256(staged.read_bytes()).hexdigest()
        os.link(staged, args.output)
        checksum = args.output.with_suffix(args.output.suffix + ".sha256")
        with checksum.open("x", encoding="utf-8") as stream:
            stream.write(f"{digest}  {args.output.name}\ncommit {commit}\n")
    print(f"Created {args.output} from {commit}, SHA-256 {digest}")


if __name__ == "__main__":
    main()
