# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Gemeinsame Vorrichtungen: Wallets einmal je Lauf (RSA-Schlüssel erzeugen kostet Zeit)."""

from __future__ import annotations

import pytest
from hilfen import WURZEL

from steerbook.beweis import record_signieren
from steerbook.extrakt import aus_claude_code
from steerbook.wallet import Wallet

KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"


@pytest.fixture(scope="session")
def wallet(tmp_path_factory):
    return Wallet.anlegen(tmp_path_factory.mktemp("wallet"))


@pytest.fixture(scope="session")
def fremde_wallet(tmp_path_factory):
    return Wallet.anlegen(tmp_path_factory.mktemp("fremd"))


@pytest.fixture(scope="session")
def signierte_records(wallet):
    """Korpusfälle 0001–0017 mit dem Salz und Schlüssel der Test-Wallet, nach Fallnummer."""
    return {
        p.stem: record_signieren(aus_claude_code(p, wallet.salz), wallet)
        for p in sorted(KORPUS.glob("*.jsonl"))
    }
