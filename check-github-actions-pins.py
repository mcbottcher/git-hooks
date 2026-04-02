#!/usr/bin/env python3
"""
Ensures GitHub Actions workflow and action files under .github/ pin actions to
commit hashes rather than tags or branch names.

Security concern: tags can be silently moved to point to a different (potentially
malicious) commit, making tag-pinned actions a supply chain attack vector.
Local actions (./path) and docker:// references are ignored.
"""

import re
import sys

HASH_RE = re.compile(r'^[0-9a-f]{7,40}$')
# Matches:  uses: owner/repo@ref  or  uses: owner/repo/subdir@ref
USES_RE = re.compile(r'^\s*-?\s*uses:\s*(?P<action>[^@\s]+)@(?P<ref>[^\s#]+)')


def check_file(path: str) -> list[str]:
    errors = []
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            if line.lstrip().startswith('#'):
                continue

            m = USES_RE.match(line)
            if not m:
                continue

            action = m.group('action')
            ref = m.group('ref').strip('\'"')

            # Skip local actions and docker image references
            if action.startswith('./') or action.startswith('docker://'):
                continue

            if not HASH_RE.match(ref):
                errors.append(
                    f"{path}:{lineno}: action '{action}' is pinned to '{ref}' (tag or branch), not a commit hash.\n"
                    f"  SECURITY: Tags can be moved to point to a different (potentially malicious) commit,\n"
                    f"  enabling a supply chain attack against your CI/CD pipeline.\n"
                    f"  Pin to a full commit SHA instead:\n"
                    f"    uses: {action}@<40-char-sha>  # {ref}"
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
