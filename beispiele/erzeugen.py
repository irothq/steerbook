# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: Apache-2.0
"""Erzeugt die Beispiele in diesem Ordner mit einer Wegwerf-Wallet (der private Schlüssel wird
nie gespeichert; jeder Lauf ergibt neue Signaturen).

    PYTHONPATH=src .venv/bin/python beispiele/erzeugen.py

- `records/`: drei Sitzungsnachweise aus dem Korpus (Fälle 0002, 0004, 0010), signiert.
- `steerbook.jwt` / `steerbook.json`: Steerbook-Nachweis über diese drei.
- `aufsicht-records/` + `aufsicht.jwt` / `aufsicht.json`: 20 erfundene Sitzungen, die genau
  Stufe 1 erreichen, und der daraus abgeleitete Aufsichtsnachweis.
- `trailer.txt`: `steerbook trailer --zusammenfassung` für den Nachweis aus Fall 0010.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

HIER = Path(__file__).resolve().parent
WURZEL = HIER.parent
sys.path.insert(0, str(WURZEL / "src"))

from steerbook.aufsicht import aufsicht_ausstellen  # noqa: E402
from steerbook.ausstellen import steerbook_ausstellen  # noqa: E402
from steerbook.beweis import record_signieren  # noqa: E402
from steerbook.extrakt import aus_claude_code  # noqa: E402
from steerbook.trailer import assisted_by, steerbook_trailer, zusammenfassung  # noqa: E402
from steerbook.validieren import record_id  # noqa: E402
from steerbook.wallet import Wallet  # noqa: E402

JETZT = datetime(2026, 11, 12, 12, 0, 0, tzinfo=UTC)
KORPUS = WURZEL / "korpus" / "steerbook-cc" / "daten"


def _json(pfad: Path, obj) -> None:
    pfad.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")


def _erfundene_sitzungen(vorlage: dict, wallet) -> list[dict]:
    """20 Sitzungen über 5 Tage, je 30 min aktiv, 5 Aufträge, jede zweite mit einer Ablehnung."""
    rs = []
    for i in range(20):
        start = datetime(2026, 9, 1, 8, 0, tzinfo=UTC) + timedelta(days=i % 5, minutes=i)
        r = {k: v for k, v in json.loads(json.dumps(vorlage)).items() if k not in ("proof",)}
        r["session_ref"] = f"{i + 1:032x}"
        r["started"] = start.strftime("%Y-%m-%dT%H:%M:%SZ")
        r["ended"] = (start + timedelta(seconds=1800)).strftime("%Y-%m-%dT%H:%M:%SZ")
        r["active_seconds"] = 1800
        r["human"] = {"prompts": 5, "interventions": 0, "interruptions": 0,
                      "rejections": i % 2, "approvals": 0, "takeovers": 0,
                      "external_edits": 0, "corrections": 0}
        r["id"] = record_id(r)
        rs.append(record_signieren(r, wallet))
    return rs


def erzeugen(ziel: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        wallet = Wallet.anlegen(Path(tmp))
        for ordner in ("records", "aufsicht-records"):
            shutil.rmtree(ziel / ordner, ignore_errors=True)
            (ziel / ordner).mkdir(parents=True)
        records = []
        for nr in ("0002", "0004", "0010"):
            r = record_signieren(aus_claude_code(KORPUS / f"{nr}.jsonl", wallet.salz), wallet)
            _json(ziel / "records" / f"{nr}.json", r)
            records.append(r)
        nachweis, jwt = steerbook_ausstellen(records, wallet, JETZT)
        (ziel / "steerbook.jwt").write_text(jwt + "\n", encoding="ascii")
        _json(ziel / "steerbook.json", nachweis)

        erfunden = _erfundene_sitzungen(records[0], wallet)
        for r in erfunden:
            _json(ziel / "aufsicht-records" / f"{r['session_ref'][-4:]}.json", r)
        nachweis, jwt, _ = aufsicht_ausstellen(erfunden, wallet, JETZT)
        (ziel / "aufsicht.jwt").write_text(jwt + "\n", encoding="ascii")
        _json(ziel / "aufsicht.json", nachweis)

        r = records[2]
        (ziel / "trailer.txt").write_text(
            zusammenfassung(r) + "\n\n" + assisted_by(r) + "\n" + steerbook_trailer(r) + "\n",
            encoding="utf-8")


if __name__ == "__main__":
    erzeugen(Path(sys.argv[1]) if len(sys.argv) > 1 else HIER)
    print("Beispiele erzeugt.")
