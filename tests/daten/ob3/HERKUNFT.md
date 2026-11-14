# Herkunft

Offizielles JSON-Schema von 1EdTech für `AchievementCredential` (Open Badges 3.0), nur als
Prüfdaten: die Tests prüfen jeden ausgestellten Nachweis dagegen. Nicht Teil des Pakets und
**nicht im Repository**: Copyright 1EdTech Consortium, Inc.; die Spezifikationslizenz von 1EdTech
(https://www.1edtech.org/standards/specification-license) erlaubt das Herunterladen und Nutzen für
Produkte, nicht ausdrücklich das Weitergeben der Datei. Deshalb holt jede Person sie selbst:

```bash
curl -sSfL -o tests/daten/ob3/ob_v3p0_achievementcredential_schema.json \
  https://purl.imsglobal.org/spec/ob/v3p0/schema/json/ob_v3p0_achievementcredential_schema.json
shasum -a 256 tests/daten/ob3/ob_v3p0_achievementcredential_schema.json
```

- Erwartet: sha256 `b7358e895f492e74055dc6bfc7ffc420d0e497f90c4579fb83d9519b86d393ea`
  (abgerufen 06.11.2026, Spezifikation Dokumentversion 1.4.5 vom 29.06.2026).
- Ohne die Datei überspringen die zehn OB-3.0-Schemaprüfungen (`pytest -rs` zeigt sie); mit einer
  abweichenden Datei schlagen sie fehl.
- In der Geschichte dieses Repositorys liegt die Datei bis Commit `286becc`.
