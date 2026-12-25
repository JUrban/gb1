"""Archived diagnostics run separately on the revisions in README.md.

Several kits contain tests with the same filenames and revision-specific imports.
Do not collect them as part of the production test suite.
"""

collect_ignore_glob = ["0[1-7]-*/test_*.py"]
