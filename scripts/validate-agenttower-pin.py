#!/usr/bin/env python3
"""Check the AgentTower pin in `contracts/agenttower-pin.yaml`.

AgentTower is an external dependency that the user supplies as a checkout.
This script checks three things, in order:

  1. THE PIN FILE is well formed: a repository, a 40-character commit and a
     sha256 tree digest.
  2. THE DOCUMENTS agree with it: every AgentTower commit named in the code
     leg's README.md and OPERATIONS.md is the pinned commit, and so is the
     commit its test runner refuses to differ from, where the runner names
     one. Skipped, and said so, where the code leg is not checked out.
  3. A SUPPLIED CHECKOUT is at the pin: its HEAD is the pinned commit, its
     tree digest matches and no tracked file is modified.

The checkout comes from `--checkout <path>`, or from `AGENTTOWER_SRC`, which
may name the checkout or its `src/` directory. With no checkout, step 3 is
reported as not checked and the script passes; `--require-checkout` makes a
missing checkout a failure, for callers about to run tests against one.

Exit status: 0 pass, 1 a finding, 2 usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

PIN = Path("contracts") / "agenttower-pin.yaml"
DOCUMENTS = ("README.md", "OPERATIONS.md")
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")
RUNNER = Path("tests") / "run.sh"
RUNNER_COMMIT = re.compile(r"^AGENTTOWER_COMMIT=(\S+)$", re.MULTILINE)
REFERENCE = re.compile(r"github\.com/([\w.-]+/[\w.-]+)/(?:tree|blob|commit)/([0-9a-f]{40})")


def read_pin(root: Path, findings: list[str]) -> dict[str, str]:
    """Return the pin's fields. The file is flat, so no YAML library is needed."""
    path = root / PIN
    if not path.is_file():
        findings.append(f"{PIN} is missing")
        return {}
    fields: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, colon, rest = line.partition("#")[0].partition(":")
        value = rest.strip().strip('"')
        if colon and value:
            fields[key.strip()] = value
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", fields.get("source_repository", "")):
        findings.append(f"{PIN}: source_repository is not an owner/name pair")
    if not HEX40.fullmatch(fields.get("commit", "")):
        findings.append(f"{PIN}: commit is not a 40-character lowercase hash")
    if fields.get("revision_kind") != "commit":
        findings.append(f"{PIN}: revision_kind must be commit, never a tag or range")
    if fields.get("digest_definition") != "sorted-ls-tree-r-v1":
        findings.append(f"{PIN}: digest_definition must be sorted-ls-tree-r-v1")
    if not HEX64.fullmatch(fields.get("tree_sha256", "")):
        findings.append(f"{PIN}: digests.tree_sha256 is not a sha256")
    return fields


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    """Run git in `cwd`. The arguments are fixed strings or the validated pin commit."""
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=False)


def check_documents(root: Path, pin: dict[str, str], findings: list[str], notes: list[str]) -> None:
    code = root / "code"
    present = [name for name in DOCUMENTS if (code / name).is_file()]
    if not present:
        notes.append("documents not checked: the code leg is not checked out")
        return
    repository = pin["source_repository"].lower()
    seen = 0
    for name in present:
        text = (code / name).read_text(encoding="utf-8")
        for match in REFERENCE.finditer(text):
            if match.group(1).lower() != repository:
                continue
            seen += 1
            if match.group(2) != pin["commit"]:
                findings.append(
                    f"code/{name} names AgentTower commit {match.group(2)}, "
                    f"but the pin is {pin['commit']}"
                )
    if not seen:
        findings.append("the code leg's documents name no AgentTower commit to compare")
    runner = code / RUNNER
    named = RUNNER_COMMIT.findall(runner.read_text(encoding="utf-8")) if runner.is_file() else []
    if not named:
        notes.append(f"runner not checked: code/{RUNNER} names no AgentTower commit")
    for commit in named:
        if commit != pin["commit"]:
            findings.append(
                f"code/{RUNNER} refuses any AgentTower commit but {commit}, "
                f"but the pin is {pin['commit']}"
            )


def tree_digest(checkout: Path, commit: str) -> str | None:
    """`sorted-ls-tree-r-v1`, as the leg pins define it."""
    listing = git(checkout, "ls-tree", "-r", "-z", commit)
    if listing.returncode != 0:
        return None
    records = sorted(record for record in listing.stdout.split(b"\0") if record)
    return hashlib.sha256(b"".join(record + b"\n" for record in records)).hexdigest()


def check_checkout(supplied: str, pin: dict[str, str], findings: list[str]) -> None:
    directory = Path(supplied).resolve()
    top = git(directory, "rev-parse", "--show-toplevel") if directory.is_dir() else None
    if top is None or top.returncode != 0:
        findings.append(f"{supplied} is not inside a git checkout")
        return
    checkout = Path(top.stdout.decode().strip())
    head = git(checkout, "rev-parse", "HEAD").stdout.decode().strip()
    if head != pin["commit"]:
        findings.append(
            f"the AgentTower checkout is at {head or 'an unknown commit'}, "
            f"but the pin is {pin['commit']}"
        )
        return
    digest = tree_digest(checkout, pin["commit"])
    if digest != pin["tree_sha256"]:
        findings.append(
            f"the AgentTower checkout's tree digest is {digest}, "
            f"but the pin records {pin['tree_sha256']}"
        )
    changed = git(checkout, "status", "--porcelain", "--untracked-files=no")
    if changed.returncode != 0 or changed.stdout.strip():
        findings.append("the AgentTower checkout has modified tracked files")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--checkout", help="an AgentTower checkout, or a directory inside one")
    parser.add_argument("--require-checkout", action="store_true",
                        help="fail when no checkout is supplied")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    findings: list[str] = []
    notes: list[str] = []
    pin = read_pin(root, findings)
    if not findings:
        check_documents(root, pin, findings, notes)
        supplied = args.checkout or os.environ.get("AGENTTOWER_SRC")
        if supplied:
            check_checkout(supplied, pin, findings)
        elif args.require_checkout:
            findings.append("no AgentTower checkout was supplied (--checkout or AGENTTOWER_SRC)")
        else:
            notes.append("checkout not checked: none was supplied")

    for note in notes:
        print(f"agenttower-pin: note: {note}")
    for finding in findings:
        print(f"agenttower-pin: FAIL: {finding}", file=sys.stderr)
    if findings:
        return 1
    print(f"agenttower-pin: ok: {pin['source_repository']} at {pin['commit']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
