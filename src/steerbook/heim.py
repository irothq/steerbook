# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Ordner der Person (Wallet, Warteschlange, Nachweise). Leicht: auch der Hook lädt ihn."""

from __future__ import annotations

import os
from pathlib import Path


def heim() -> Path:
    return Path(os.environ.get("STEERBOOK_HOME") or Path.home() / ".steerbook")
