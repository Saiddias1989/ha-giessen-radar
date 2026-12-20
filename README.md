# Gießen-Familienradar für Home Assistant

Eigenständige Community-Integration. Öffentliche Veranstaltungen aus dem Gießener Stadtkalender und dem Kalender des Mathematikums. Kein Benutzerkonto, kein API-Schlüssel, keine Buchungen und keine automatische Push.

## Installieren

[Im Home Assistant Marketplace als benutzerdefiniertes Repository öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=Saiddias1989&repository=ha-giessen-radar&category=integration). Danach **Gießen-Familienradar** in Einstellungen → Geräte & Dienste hinzufügen.

### Manuell installieren

1. Den Ordner custom_components/giessen_radar in die Konfiguration kopieren und Home Assistant neu starten.
2. In Einstellungen → Geräte & Dienste → Integration hinzufügen nach Gießen-Familienradar suchen.
3. Bei Bedarf die Markdown-Karte aus dashboard.yaml einfügen. Den Sensor-Namen nach der Installation prüfen.

Die Integration fragt die Quellen beim Start und dann alle zwölf Stunden ab. Wochenenden werden bevorzugt, maximal drei Empfehlungen werden angezeigt. Die Auswahl ist ein einfacher Textfilter und ersetzt keine Prüfung von Alter, Preis, Anmeldung oder kurzfristigen Änderungen beim Veranstalter. Fehlt eine Quelle, zeigt die Karte das statt stillschweigend aktuell wirkender alter Ergebnisse an.

## Tests

Python-Syntax: python3 -m compileall -q custom_components/giessen_radar
Öffentliche Quellen: python3 smoke.py (die stichtagsbezogenen Erwartungen an Demo-Veranstaltungen sind nach Dezember 2026 anzupassen).
