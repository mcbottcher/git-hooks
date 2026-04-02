#!/usr/bin/env python3
"""
Ensures .pre-commit-config.yaml/.yml files use commit hashes in rev: fields.

Security concern: tags can be silently moved to point to a different (potentially
malicious) commit, making tag-pinned dependencies a supply chain risk.
"""

import re
import sys

HASH_RE = re.compile(r'^[0-9a-f]{7,40}$')
REV_RE = re.compile(r'^(?P<indent>\s*)rev:\s*(?P<rev>[^\s#]+)')


def check_file(path: str) -> list[str]:
    errors = []
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            # Skip comment lines
            if line.lstrip().startswith('#'):
                continue

            m = REV_RE.match(line)
            if not m:
                continue

            rev = m.group('rev').strip('\'"')
            if not HASH_RE.match(rev):
                errors.append(
                    f"{path}:{lineno}: rev '{rev}' is a tag, not a commit hash.\n"
                    f"  SECURITY: Tags can be moved to point to a different (potentially malicious) commit.\n"
                    f"  Pin to a full commit SHA instead:\n"
                    f"    rev: <40-char-sha>  # was: {rev}"
                )
    return errors


def main(argv: list[str]) -> int:
    all_errors = []
    for path in argv[1:]:
        all_errors.extend(check_file(path))

    for error in all_errors:
        print(error)

    return 1 if all_errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
