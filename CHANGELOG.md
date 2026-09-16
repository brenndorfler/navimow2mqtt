# Changelog

Dieses Projekt folgt [Semantic Versioning](https://semver.org/). Release Notes werden aus den
Einträgen des jeweiligen Versionsabschnitts erstellt.

## Unreleased

- 0.8.0: Optionalen, standardmäßig deaktivierten lokalen MQTT-Control-Kanal für
  `start`, `pause`, `resume`, `dock` und experimentelles `stop` ergänzt.

## 0.6.2 - 2026-08-11

- Hilfsskript für kontrollierte Docker-Aktualisierungen ergänzt.

## 0.6.1 - 2026-08-11

- Verständliche Fehlerausgabe für nicht erreichbare lokale MQTT-Broker ergänzt.

## 0.6.0 - 2026-08-10

- Praktisch verifizierte Location-Felder in den stabilen MQTT-Vertrag übernommen.

## 0.5.0 - 2026-08-07

- Offline-Discovery, Location-Telemetrie und CSV-Export ergänzt.

## 0.4.0 - 2026-08-07

- Beobachteten read-only Location-Kanal ergänzt.

## 0.3.0 - 2026-08-07

- Sicheren automatischen OAuth-Token-Refresh ergänzt.

## 0.2.0 - 2026-08-07

- Browserbasierten OAuth-Login und Offline-Payloadanalyse ergänzt.

## 0.1.0 - 2026-08-05

- Read-only MVP mit externem Access-Token und netzwerkfreiem Fake-Cloudadapter.
- Geräteerkennung, Segway-MQTT-Status, HTTP-Fallback und normalisierte Snapshots.
- Retained lokaler MQTT-Vertrag, Last Will, Dockerbetrieb und Tests.
