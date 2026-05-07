"""Pytest configuration for local optimizer tests.

The optimizer package is not packaged yet during this phase, so tests add the
app directory to ``sys.path`` explicitly. This keeps the initial contract tests
simple while the packaging story is still being built.
"""

from __future__ import annotations

import sys
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]

if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))
