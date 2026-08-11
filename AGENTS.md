# AGENTS.md

# Projekt: navimow2mqtt

## Ziel

navimow2mqtt stellt eine Brücke zwischen der offiziellen Segway-Navimow-Cloud und einem lokalen MQTT-Broker bereit.

Primäres Ziel ist die Integration in FHEM über MQTT2_DEVICE.

Die MQTT-Schnittstelle soll jedoch generisch sein, sodass auch Home Assistant, Node-RED, ioBroker oder n8n problemlos angebunden werden können.

Es wird **keine direkte FHEM-Abhängigkeit** implementiert.

---

# Projektphilosophie

Das Projekt soll

- einfach verständlich
- sauber dokumentiert
- robust
- sicher
- gut testbar
- Docker-fähig

sein.

Es handelt sich ausdrücklich **nicht** um einen schnellen Proof of Concept, sondern um ein langfristig wartbares Open-Source-Projekt.

---

# Referenzprojekte

Die folgenden Verzeichnisse enthalten unveränderte Upstream-Repositories:

```
references/navimow-sdk
references/NavimowHA
```

Diese dienen ausschließlich als technische Referenz.

Sie dürfen niemals verändert werden.

---

# Entwicklungsstrategie

Vor jeder Implementierung gilt:

1. Zuerst den Quellcode der Referenzprojekte analysieren.
2. Verstehen.
3. Dokumentieren.
4. Erst danach implementieren.

Niemals Annahmen über unbekannte APIs treffen.

Nicht dokumentiertes Verhalten muss ausdrücklich als Vermutung gekennzeichnet werden.

---

# Projektstruktur

```
navimow2mqtt/

src/navimow2mqtt/

cloud/
mqtt/
model/
util/

tests/

docs/

Dockerfile
compose.yaml

README.md
CHANGELOG.md
SECURITY.md

AGENTS.md
```

---

# Erster Meilenstein

Der erste Meilenstein ist ausschließlich lesend.

Es werden keinerlei Steuerbefehle an den Mäher gesendet.

Folgende Funktionen werden implementiert:

- Anmeldung an der Segway Cloud
- Geräte finden
- MQTT-Verbindung herstellen
- Status abonnieren
- Batteriestand
- Mähstatus
- Dockingstatus
- Online/Offline
- sauberes Reconnect
- lokales MQTT bedienen

---

# Zweiter Meilenstein

Erst nach erfolgreichem Abschluss von Meilenstein 1:

- Start
- Pause
- Resume
- Dock
- spätere Kartendaten
- weitere Sensordaten

---

# MQTT-Konzept

Standardtopic:

```
navimow2mqtt
```

Pro Gerät:

```
navimow2mqtt/<device>/availability

navimow2mqtt/<device>/state

navimow2mqtt/<device>/battery

navimow2mqtt/<device>/status
```

availability verwendet MQTT Last Will.

availability, battery, state und status sind retained.

Status wird als JSON veröffentlicht.

---

# Konfiguration

Konfiguration ausschließlich über

- Umgebungsvariablen
- .env

Keine Zugangsdaten im Quellcode.

Keine Zugangsdaten im Repository.

---

# Docker

Docker ist First-Class-Citizen.

Der Container soll

- als non-root laufen
- Healthcheck besitzen
- Restart Policy unterstützen
- möglichst klein sein

---

# Logging

Verwendung des Python-Logging-Moduls.

Log-Level:

- ERROR
- WARNING
- INFO
- DEBUG

Keine Tokens oder Passwörter in Logdateien.

---

# Sicherheit

Sicherheit besitzt hohe Priorität.

Grundregeln:

- keine Shell-Aufrufe aus MQTT
- keine dynamischen eval()
- keine geheimen Daten im Log
- Eingaben validieren
- Timeouts setzen
- Backoff bei Reconnect
- Exceptions sauber behandeln

---

# Codequalität

Gewünscht sind

- Typannotationen
- kleine Module
- verständliche Klassennamen
- sprechende Variablennamen
- Docstrings

Vor jedem Commit:

- Ruff
- Tests
- keine Warnungen

---

# Tests

Es werden Unit-Tests erstellt für:

- MQTT Topic-Erzeugung
- Statusnormalisierung
- Payload-Erzeugung
- Konfigurationsparser

Cloudzugriffe werden gemockt.

---

# Dokumentation

README aktuell halten.

Technische Erkenntnisse aus den Referenzprojekten werden unter

```
docs/
```

dokumentiert.

Architekturentscheidungen werden begründet.

---

# Git-Regeln

Kleine Commits.

Sprechende Commit-Messages.

Keine automatisch generierten Dateien committen.

Keine Zugangsdaten committen.

---

# Zielplattform

Entwicklungsplattform:

Windows mit VS Code.

Produktivsystem:

Docker auf Linux.

---

# Zielhardware

Primäre Testplattform:

Segway Navimow i210 Lidar Pro

Weitere Modelle sollen möglichst ohne Codeänderungen unterstützt werden.

---

# Zielintegration

Referenzplattform ist FHEM.

Die MQTT-Schnittstelle bleibt jedoch vollständig generisch.

Es dürfen keinerlei FHEM-spezifische Annahmen im Python-Code entstehen.

---

# Grundsatz

Lieber eine Woche länger entwickeln als technische Schulden aufzubauen.

Qualität geht vor Geschwindigkeit.
