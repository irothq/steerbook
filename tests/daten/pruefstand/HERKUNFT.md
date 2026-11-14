# Herkunft

Kopie des eingefrorenen Prüfstand-Schemas v1 (`pruefstand/fall/v1`, `pruefstand/korpus/v1`) aus
dem Schwesterprojekt Conformbench (früher Prüfstand), damit der Korpus `steerbook-cc` ohne
Nachbarordner geprüft werden kann. Lizenz der beiden Schemadateien: CC0-1.0
(`LICENSES/CC0-1.0.txt`).

- Quelle: Conformbench `src/…/schema/`, Commit `02abd70` («Prüfstand Block 2: Fallschema v1,
  Korpus-Profil und Validator»), kopiert am 06.11.2026.
- `fall.schema.json` sha256 `fbd73fc25885b3af8e856a8106da06c5c2fa0c685c65dfd32ac8f5b1595d1aae`
- `korpus.schema.json` sha256 `0624f9ad4c82cc1fa2e46d4f83997fa52495210af7229c65203fd2f4c803382a`

`tests/test_korpus.py` vergleicht mit dem Nachbarordner, wenn es ihn gibt, und meldet Abweichung
(der Titel trägt den Produktnamen und zählt nicht).
