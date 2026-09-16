# navimow2mqtt

`navimow2mqtt` ist eine Brücke von der offiziellen Segway-Navimow-Cloud zu einem lokalen MQTT-Broker. Die Topicstruktur ist generisch und insbesondere für FHEM `MQTT2_DEVICE`, Home Assistant, Node-RED, ioBroker und n8n geeignet. Es gibt keine FHEM-Abhängigkeit.

> **Projektstatus:** Frühe öffentliche Version. Der Cloudzugriff basiert auf beobachtetem und in
> den Referenzprojekten belegtem Verhalten, nicht auf einer öffentlich zugesicherten Segway-API.

## Features

- Read-Telemetrie sowie optionaler, streng allow-gelisteter lokaler Mähersteuerkanal
- Mehrere Mäher, normalisierte Zustände, Batterie und Availability
- Explizite Segway-MQTT-Subscriptions ohne Wildcards
- Retained lokaler MQTT-Vertrag mit Last Will und sauberem Shutdown
- Sicherer Tokenimport, experimenteller Browser-Login und automatischer dateibasierter Refresh
- Netzfreier Fake-Modus sowie Offline-Recorder-, Analyse-, Discovery- und Exportwerkzeuge
- Docker-Image als non-root mit Alive-only-Healthcheck

## Screenshot

<!-- Vor dem öffentlichen Release optional einen redigierten Screenshot der MQTT-Readings
unter docs/assets/ ergänzen. Keine Geräte-IDs, Tokens oder Standortdaten abbilden. -->

_Screenshot folgt. Bis dahin zeigt der Abschnitt [MQTT-Vertrag](#mqtt-vertrag) die vollständige
öffentliche Schnittstelle._

## Architektur

```text
Segway REST ── Geräte/MQTT-Credentials ─┐
                                       ├─► Normalisierung/Cache ─► lokaler MQTT-Broker
Segway MQTT ── read-only Telemetrie ───┘
                         │
                         └─► optionaler RAW-Recorder ─► Offline-Analyse/Export
```

Cloud-REST, Cloud-MQTT und lokaler MQTT-Publisher sind getrennte Adapter. Details und belegte
Upstream-Stellen stehen in [docs/architecture-proposal.md](docs/architecture-proposal.md) und
[docs/upstream-analysis.md](docs/upstream-analysis.md).

## Authentifizierung

Das Projekt verarbeitet niemals Segway-Benutzernamen oder -Passwörter. Für den Bridgebetrieb
werden Fake-Modus oder ein per Umgebung beziehungsweise privater Tokendatei bereitgestellter
Access-Token unterstützt.

### OAuth Login (experimentell)

Zusätzlich steht ein **experimenteller** Browser-Flow zur Verfügung:

```bash
navimow-auth login
navimow-auth login --no-browser
navimow-auth show
navimow-auth validate --offline
navimow-auth validate --online
navimow-auth refresh
```

Der Login findet ausschließlich im Segway-Browserfenster statt. Das Tool bindet standardmäßig
`127.0.0.1:8765`, empfängt `/oauth/callback`, tauscht den Authorization Code aus und validiert
anschließend read-only über `MowerAPI.async_get_devices()`. `--no-validate` schaltet diese
Standardvalidierung ab. `--force` ist zum Überschreiben einer vorhandenen Tokendatei nötig.
`NAVIMOW_AUTH_HOST`, `NAVIMOW_AUTH_PORT`, `NAVIMOW_AUTH_TIMEOUT_SECONDS` und
`NAVIMOW_TOKEN_FILE` konfigurieren den lokalen Ablauf. Eine Bindung an `0.0.0.0` erfordert den
ausdrücklich unsicheren Schalter `--allow-unsafe-bind`.

Authorize URL, Token URL, Client-ID, Client-Secret und API-Basis-URL stammen aus dem offiziellen
NavimowHA-Stand `2331841f1fbb5b28440228426469d2ceab0cbb28`. Der Flow fügt weder Scope noch
PKCE hinzu. Die fehlende PKCE-Verwendung ist aus NavimowHAs Nutzung von
`LocalOAuth2Implementation` statt einer PKCE-Variante abgeleitet, nicht durch einen realen
Segway-Test belegt. Ebenso ist unbekannt, ob Segway beliebige localhost-Redirect-URIs akzeptiert.
Der voreingestellte FRA-Endpunkt ist möglicherweise nicht für alle Regionen gültig.

### Token-Datei und Refresh

Die Tokendatei liegt standardmäßig unter `~/.config/navimow2mqtt/token.json`. Verzeichnis und
Datei erhalten `0700` beziehungsweise `0600`; geschrieben wird atomisch und ohne Symlinks. Die
Bridge verwendet zuerst `NAVIMOW_ACCESS_TOKEN`, danach eine mit `NAVIMOW_TOKEN_FILE` gewählte
Datei und schließlich diesen Standardpfad. Im Fake-Modus wird keine Tokenquelle gelesen.
Hinweise zum vorhandenen HA-Token stehen in
[docs/token-import-from-home-assistant.md](docs/token-import-from-home-assistant.md), offene
Protokollfragen in [docs/oauth-open-questions.md](docs/oauth-open-questions.md).

Dateibasierte Tokens werden anhand von `expires_at`, ersatzweise `obtained_at + expires_in`,
geprüft. Liegt die Restlaufzeit innerhalb von `NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS` (Standard
300 Sekunden), verwendet die Bridge den gespeicherten Refresh-Token vor dem Cloudstart. Nach
einem REST-401 erfolgt höchstens ein Refresh mit genau einem kontrollierten Request-Retry. Beim
Cloud-MQTT-Reconnect wird der Token vor dem Abruf neuer MQTT-Credentials erneut geprüft. Ein
`NAVIMOW_ACCESS_TOKEN` aus der Umgebung wird weder gespeichert noch automatisch erneuert.

`navimow-auth show` zeigt ausschließlich sichere Laufzeitmetadaten. `validate --offline` prüft
Datei und lokalen Ablaufstatus ohne Netzwerk; `validate --online` validiert nach einem eventuell
nötigen Refresh über die read-only Geräteerkennung. `navimow-auth refresh` erzwingt genau einen
Refresh und ersetzt die Datei atomisch. Keiner der Befehle gibt Tokenwerte aus.

Unterstützte Bridge-Betriebsarten:

- `NAVIMOW_FAKE_MODE=true`: simulierte Cloudquelle; kein Zugriff auf die Segway Cloud. Der lokale MQTT-Broker wird weiterhin verwendet.
- `NAVIMOW_FAKE_MODE=false`: read-only Cloudbetrieb mit Env-Token oder sicherer Tokendatei.

Der voreingestellte FRA-REST-Endpunkt ist in NavimowHA belegt. Seine allgemeine Gültigkeit für Konten außerhalb dieser Region ist nicht belegt. `NAVIMOW_API_BASE_URL` ist deshalb überschreibbar; das Projekt erfindet keine Regionslogik.

## Installation und Start

Python 3.11 oder neuer wird benötigt.

Der MVP ist auf `navimow-sdk==0.1.2` festgelegt, weil Konstruktion, Callbacks und der
notwendige Raw-Payload-Guard gegen genau diesen analysierten SDK-Stand geprüft wurden.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
cp .env.example .env
navimow2mqtt
```

Ein begrenzter REST-Diagnoselauf ohne lokale oder Cloud-MQTT-Verbindung ist möglich mit:

```bash
navimow2mqtt --check-cloud
```

Er ruft ausschließlich Geräteerkennung und Abruf der MQTT-Verbindungsdaten auf und gibt weder
Gerätedaten noch Credentials aus.

Die Konfiguration erfolgt ausschließlich über Umgebung oder `.env`. Im echten Modus sind mindestens `NAVIMOW_ACCESS_TOKEN` und `MQTT_HOST` erforderlich. Alle Optionen und sicheren Defaults stehen in `.env.example`. Tokens und Passwörter niemals committen.

### Cloud-MQTT-Empfangs-Watchdog

Der standardmäßig aktivierte Watchdog prüft nur eine bereits erfolgreich aufgebaute
Cloud-MQTT-Verbindung, nachdem mindestens eine Cloud-Payload eingetroffen ist. Er verwendet
120 Sekunden ohne Payload, wenn mindestens ein Gerät den normalisierten Zustand `mowing` oder
`returning` hat; bei allen anderen bekannten Zuständen gelten 2.700 Sekunden. Der beobachtete
Location-Wert `vehicleState=4` gilt zusätzlich als 300 Sekunden langer Aktivitätshinweis und
überschreibt den normalisierten Hauptzustand nicht dauerhaft.

`NAVIMOW_WATCHDOG_CHECK_INTERVAL_SECONDS` (Standard 15) bestimmt das Prüfintervall;
`NAVIMOW_WATCHDOG_COOLDOWN_SECONDS` (Standard 300) verhindert wiederholte Reconnects. Ein
Auslösen verwendet den vorhandenen kontrollierten SDK-Disconnect und damit den bestehenden
Token-/Credential-Refresh- und Reconnect-Pfad. Es verändert keine MQTT-Payloads oder Topics.

### Predictive Start Guard

Der optionale, standardmäßig aktivierte Predictive Start Guard lernt bestätigte
`docked → active`-Starts je Gerät in `/app/data/start-history.json`. Unvollständig beobachtete
Starts werden nicht für die Prognose verwendet. Nach mindestens zwei eng beieinanderliegenden
Starts wird ein robuster lokaler Tageszeit-Median gelernt; ein Wochentagsmodell wird erst ab drei
stabilen Samples bevorzugt. Die letzten sieben Starts dürfen die robuste Langzeitprognose
begrenzt an saisonale Verschiebungen anpassen.

Fünf Minuten vor dem erwarteten Start und zum erwarteten Zeitpunkt prüft der Guard ausschließlich
die Frische des betreffenden Geräts. Bei `docked` und mehr als 300 Sekunden ohne dessen
Cloud-Payload verwendet er denselben kontrollierten Cloud-MQTT-Rebuild wie der Empfangs-Watchdog.
Andere Geräte können einen stillen Zielmäher nicht gesund erscheinen lassen. Die relevanten
Variablen beginnen mit `NAVIMOW_PREDICTIVE_GUARD_`; sichere Defaults stehen in `.env.example`.

### Docker Quick Start

Voraussetzung ist ein erreichbarer MQTT-Broker. Der Beispielhost `mqtt` funktioniert nur, wenn
ein entsprechend benannter Broker im selben Docker-Netzwerk läuft. Nach dem Klonen daher `.env`
prüfen und mindestens `MQTT_HOST` anpassen:

```bash
git clone https://github.com/brenndorfler/navimow2mqtt.git
cd navimow2mqtt
cp .env.example .env
docker compose up --build -d
```

Mit dem voreingestellten `NAVIMOW_FAKE_MODE=true` gibt es keine Segway-Cloudzugriffe. Für den
echten Betrieb zuerst den Browser-Login auf einem vertrauenswürdigen Host ausführen oder einen
Access-Token bereitstellen und danach `NAVIMOW_FAKE_MODE=false` setzen.

## MQTT-Vertrag

### Stabile Topics

Alle Veröffentlichungen verwenden den konfigurierten QoS und sind retained:

```text
navimow2mqtt/bridge/status
navimow2mqtt/<device>/availability
navimow2mqtt/<device>/state
navimow2mqtt/<device>/battery
navimow2mqtt/<device>/status
```

Bridge-Status ist `starting`, `online`, `degraded`, `auth_required` oder `offline`. Der Last Will setzt `bridge/status` retained auf `offline`. Beim regulären Shutdown wird derselbe Wert aktiv veröffentlicht.

Das Statusdokument hat `schema_version: 1` und enthält Geräte-ID, Name, Availability, State, Batterie, UTC-Empfangszeit, Quelle, optionalen Rohstatus und Stale-Markierung. Ist Batterie unbekannt, enthält JSON `null`. Das skalare Battery-Topic wird dann mit einem retained Zero-Byte-Publish gelöscht; es wird niemals fälschlich `0` veröffentlicht.

Zulässige States sind `unknown`, `idle`, `docked`, `charging`, `mowing`, `paused`, `returning` und `error`. Stille bedeutet nicht automatisch offline: veraltete Daten erhalten `availability=unknown` und `stale=true`.

Bei genau einem Gerät ersetzt `NAVIMOW_DEVICE_ALIAS` dessen Topicsegment. Bei mehreren
Geräten wird der globale Alias mit einem stabilen Hash der Geräte-ID ergänzt, damit sich die
retained Topics nicht überschneiden.

### Mower commands

Lokale Steuerung ist aus Sicherheitsgründen standardmäßig deaktiviert. Sie wird ausschließlich
mit `NAVIMOW_COMMANDS_ENABLED=true` aktiviert und akzeptiert dann nur UTF-8-Text auf diesem
Topic (Groß-/Kleinschreibung und umgebender Whitespace sind egal):

```text
navimow2mqtt/<device-topic-id>/set/command
```

`<device-topic-id>` ist exakt dasselbe Topicsegment wie bei `state` und `location` (einschließlich
eines eventuellen Alias-/Hash-Suffixes bei mehreren Geräten), nicht zwingend die rohe Seriennummer.

Erlaubte Payloads und konservative Voraussetzungen des zuletzt frischen normalisierten States:

- `start`: `docked` oder `idle`
- `pause`: `mowing`
- `resume`: `paused`
- `dock`: `mowing`, `paused` oder `idle`
- `stop`: `mowing` oder `paused` (experimentell, siehe unten)

Der Zustand muss jünger als `NAVIMOW_STATE_STALE_SECONDS` sein. Ein unbekanntes Gerät, eine
unbekannte Payload oder eine unzulässige/veraltete State-Kombination wird nicht an die Cloud
weitergegeben. Jeder Empfang erzeugt ein nicht-retained JSON-Ergebnis auf:

```text
navimow2mqtt/<device-topic-id>/command/result
```

`accepted` bedeutet ausschließlich, dass das Gateway validiert hat und genau ein SDK-Write ohne
unmittelbare Exception zurückkehrte. Es ist keine Bestätigung einer physischen Zustandsänderung;
diese wird weiterhin nur aus normaler Cloud-Telemetrie abgeleitet. Es gibt keine automatischen
Command-Retries. Ein erneutes MQTT-Publish ist ein neuer Steuerbefehl.

```bash
mosquitto_pub -h <broker> -t 'navimow2mqtt/<device-topic-id>/set/command' -m 'pause'
mosquitto_sub -h <broker> -t 'navimow2mqtt/<device-topic-id>/command/result' -v
```

> **STOP ist experimentell.** `navimow-sdk` definiert `MowerCommand.STOP` derzeit als
> `action.devices.commands.StartStop` mit `{ "on": false }`. Ob dies einen Auftrag pausiert,
> beendet, zurücksetzt oder modell-/firmwareabhängig anders wirkt, ist nicht offiziell geklärt.
> Bis zur Klärung von [navimow-sdk issue #22](https://github.com/segwaynavimow/navimow-sdk/issues/22)
> nur beaufsichtigt testen.

Wer auf `navimow2mqtt/+/set/command` publizieren darf, kann den physischen Mäher steuern. Den Broker
nicht öffentlich exponieren, MQTT-Authentifizierung und ACLs verwenden und Sensor-/FHEM-Clients
möglichst nur Leserechte geben. Ein generisches ACL-Beispiel:

```text
# Automation user
topic write navimow2mqtt/+/set/command
topic read  navimow2mqtt/#

# Read-only user
topic read navimow2mqtt/#
```

## Fake-Modus

Der Fake-Cloudadapter öffnet keine HTTP-, DNS- oder Segway-MQTT-Verbindung. Er simuliert nacheinander Docked 80 %, Mowing 79 %, Returning 45 %, Charging 44 % und Unknown ohne Batterie. Die Ausgabe geht weiterhin an den konfigurierten lokalen MQTT-Broker. Tests injizieren einen speicherinternen Publisher und benötigen keinerlei Netzwerk.

## Docker und Docker Compose

```bash
cp .env.example .env
docker compose up --build -d
```

Das Image läuft als non-root, behandelt SIGTERM im asyncio-Loop und enthält keine Secrets. Der Healthcheck prüft absichtlich nur, ob der Prozess lebt: Ein transient degradiertes Cloudsystem soll nicht durch Docker beendet werden. Der fachliche Zustand steht auf `bridge/status`.

### GitHub Container Registry (empfohlen)

Für normale Installationen wird das veröffentlichte GHCR-Image empfohlen:

```bash
docker pull ghcr.io/brenndorfler/navimow2mqtt:latest
docker run --rm --env-file .env ghcr.io/brenndorfler/navimow2mqtt:latest
```

Compose unterstützt lokales Bauen und das Registry-Image. Für GHCR:

```bash
export NAVIMOW_IMAGE=ghcr.io/brenndorfler/navimow2mqtt:latest
docker compose pull
docker compose up --no-build -d
```

Für eine dateibasierte Anmeldung muss die Tokendatei zusätzlich read-only in den Container
eingehängt und `NAVIMOW_TOKEN_FILE` auf diesen Containerpfad gesetzt werden. Ein Env-Token kann
direkt über die nicht versionierte `.env` bereitgestellt werden.

## Home Assistant

Die Bridge veröffentlicht Standard-MQTT-Topics und benötigt keine Custom Integration in Home
Assistant. MQTT-Sensoren können beispielsweise aus
`navimow2mqtt/<device>/state`, `battery`, `availability` oder den JSON-Dokumenten erzeugt werden.
Discovery-Payloads veröffentlicht das Projekt derzeit bewusst nicht; Entitäten werden daher
manuell in Home Assistant konfiguriert.

## FHEM

In FHEM kann ein `MQTT2_DEVICE` die retained Topics direkt über `readingList` übernehmen. Ein
Beispiel für die stabilen Location-Readings steht im Abschnitt
[Beobachteter Location-Kanal](#beobachteter-location-kanal). Gerätealias und MQTT-Basistopic
sollten vorab stabil gewählt werden, damit bestehende Readings nicht wechseln.

## Fehlersuche

Kann die Bridge den konfigurierten lokalen Broker nicht erreichen, beendet sie sich ohne
Python-Traceback mit der Meldung:

```text
Lokaler MQTT-Broker nicht erreichbar.
```

Mögliche Ursachen sind ein falscher `MQTT_HOST`, ein falscher `MQTT_PORT`, ein nicht laufender
Broker, eine Firewallregel oder ein nicht passendes Docker-Netzwerk. Mit `LOG_LEVEL=DEBUG` werden
zusätzlich Typ und Meldung der zugrunde liegenden Verbindungsexception protokolliert. Zugangsdaten
werden dabei nicht ausgegeben.

## Entwicklung

### Developer Mode: Cloud-MQTT beobachten

Mit `NAVIMOW_RECORD_RAW=true` speichert die Bridge jede akzeptierte JSON-Nachricht der Kanäle
`state`, `attributes`, `event` und `location` zusätzlich unter
`data/raw-mqtt/YYYY-MM-DD/`. Der Standard ist
`false`; der lokale MQTT-Vertrag und die normale Verarbeitung bleiben unverändert. OAuth-Token,
Cloud-MQTT-Credentials, Cookies und entsprechend benannte Payloadfelder werden vor dem Schreiben
redigiert. Die Dateien enthalten trotzdem Gerätekennungen und möglicherweise weitere private
Mäherdaten. `data/` ist deshalb git-ignoriert und sollte nicht ungeprüft weitergegeben werden.
Datumsrotation und Zeitstempel verwenden UTC; der Dateiname enthält den dateisicher
normalisierten Gerätenamen und den beobachteten Kanal. Ungültige oder übergroße Nachrichten
bleiben entsprechend der bestehenden Eingangsvalidierung verworfen.

Die beobachteten Dateien werden ausschließlich offline ausgewertet:

```bash
navimow-analyze
```

Der Befehl regeneriert [mqtt-payloads.md](docs/mqtt-payloads.md),
[mqtt-event-sequence.md](docs/mqtt-event-sequence.md) und
[mqtt-statistics.md](docs/mqtt-statistics.md). Er vereinigt verschachtelte Feldpfade, dokumentiert
Typen, Häufigkeit, Min/Max, beobachtete Enum-Werte und Änderungen. Zustandsfolgen sind reine
Beobachtungen und keine hergeleitete Segway-Zustandsmaschine. Mit `--input` und `--docs-dir`
können für isolierte Auswertungen andere Verzeichnisse gewählt werden.

### Discovery / Protocol Research

`navimow-discover` untersucht ausschließlich bereits vorhandene Recorderdateien. Der Befehl
öffnet weder HTTP- noch MQTT-Verbindungen und verändert den produktiven Bridgebetrieb nicht:

```bash
navimow-discover --summary
navimow-discover
```

Standardmäßig werden `data/raw-mqtt/` gelesen und acht Forschungsberichte unter `docs/` erzeugt.
Filter stehen über `--device`, `--since`, `--until` und
`--correlation-window-seconds` zur Verfügung. Die Berichte inventarisieren Felder, mögliche Enums,
Änderungsverhalten, zeitliche Korrelationen, Events, Attributes und unbekannte Topics. Alle
Ergebnisse sind Beobachtungen und keine Protokollspezifikation. Neue Felder werden niemals
automatisch normalisiert, abonniert oder lokal per MQTT veröffentlicht; eine Interpretation setzt
manuelle Verifikation voraus.

Geräte-IDs und mögliche Seriennummern/MAC-Adressen werden standardmäßig maskiert. Mit
`--include-device-ids` können Geräte-IDs für eine rein lokale Untersuchung sichtbar gemacht
werden. So erzeugte Berichte sind nicht zur Veröffentlichung geeignet. Credentialfelder bleiben
auch mit diesem Schalter redigiert. Die angegebene Generierungszeit entspricht für stabile Diffs
dem letzten analysierten Inputzeitpunkt.

### Offline-CSV-Export

`navimow-export` liest ausschließlich bereits aufgezeichnete Location-Dateien und öffnet weder
Cloud-, API- noch MQTT-Verbindungen:

```bash
navimow-export \
  --input data/raw-mqtt \
  --output exports/location.csv
```

Standardmäßig entsteht eine UTF-8-CSV mit Semikolon als Trennzeichen. Je gültigem
Location-Objekt wird eine chronologisch sortierte Zeile geschrieben; Location-Arrays ergeben
mehrere Zeilen in ihrer ursprünglichen Reihenfolge. `--device`, `--since` und `--until` filtern
lokal. `--delimiter` und `--decimal-point` passen regionale CSV-Formate an. Mit `--include-raw`
wird das jeweilige, bereits sicherheitsredigierte Recorder-Sample als kompaktes JSON ergänzt.
Die CSV eignet sich direkt für Excel, LibreOffice Calc, Python/Pandas, QGIS und
XY-Punktdiagramme.

### Beobachteter Location-Kanal

Die Bridge abonniert zusätzlich explizit
`/downlink/vehicle/<device-id>/realtimeDate/location`. Dieser Kanal stammt aus der beobachteten
Community-Integration ioBroker.navimow und gehört nicht zu den bisher analysierten offiziellen
NavimowHA-Subscriptions. Ein Wildcard-Topic wird nicht verwendet.

Gültige Werte erscheinen retained unter
`<base>/<device>/location/{x,y,theta,mowing_percentage,vehicle_state_raw}` sowie unter
`<base>/<device>/location/{current_mow_boundary,current_mow_progress,partition_ids,action_raw,type_raw,mowing_week_area,subtotal_area}`;
das versionierte
Gesamtdokument liegt unter `<base>/<device>/location/status`. X und Y sind lokale/relative
Koordinaten, keine GPS-Werte. `vehicle_state_raw` wird nicht interpretiert. Fehlende oder ungültige
Teilfelder löschen mangels belegtem Upstream-Löschsignal keinen bekannten retained Skalarwert.
Location kann als einzelnes JSON-Objekt oder als Array mehrerer Punkte eintreffen. Die Bridge
verarbeitet gültige Objekt-Elemente in Reihenfolge; der letzte gültige Punkt wird zum aktuellen
Snapshot. Der RAW-Recorder bewahrt das empfangene Array einschließlich nicht interpretierbarer
Elemente nach Sicherheitsredaktion. `navimow-analyze` weist Location-Payloads und die darin
enthaltenen gültigen Samples getrennt aus.

`current_mow_boundary` ist eine beobachtete interne ID; einzelne IDs werden nicht benannt oder
interpretiert. `current_mow_progress` bleibt ein Rohwert im beobachteten Bereich 0–10000 und wird
nicht in Prozent umgerechnet. `partition_ids` bewahrt die Reihenfolge als kompaktes JSON-Array.
`action_raw` und `type_raw` bleiben uninterpretierte Integer. Ein wirklicher Boundary-Wechsel
erzeugt zusätzlich einmalig ein nicht-retained JSON-Event unter
`<base>/<device>/location/boundary_transition`; erster Wert, Wiederholungen, ungültige und ältere
Samples erzeugen kein Event. Details stehen in
[stable-location-fields.md](docs/stable-location-fields.md).

Praktisch verifiziert, aber nicht offiziell durch Segway dokumentiert, beschreibt
`mowing_week_area` die gemähte Fläche der vergangenen Woche, `subtotal_area` die zuletzt gemähte
Fläche und `partition_ids` die zu mähenden Flächen eines manuellen Vorgangs mit „Jetzt mähen“ und
„Mähablauf anpassen“. Eine Einheit der beiden Flächenwerte ist nicht ausreichend belegt;
`partition_ids` enthält ausschließlich interne IDs ohne automatisch abgeleitete Flächennamen.

Für FHEM `MQTT2_DEVICE` können die Topics beispielsweise direkt auf Readings abgebildet werden:

```text
navimow2mqtt/<device>/location/current_mow_boundary:.* currentMowBoundary
navimow2mqtt/<device>/location/current_mow_progress:.* currentMowProgress
navimow2mqtt/<device>/location/partition_ids:.* partitionIds
navimow2mqtt/<device>/location/mowing_week_area:.* mowingWeekArea
navimow2mqtt/<device>/location/subtotal_area:.* subtotalArea
navimow2mqtt/<device>/location/action_raw:.* actionRaw
navimow2mqtt/<device>/location/type_raw:.* typeRaw
navimow2mqtt/<device>/location/boundary_transition:.* boundaryTransition
```

### Experimentelle Topics: Location Fields

Zusätzliche, noch nicht semantisch belegte Location-Felder können ausdrücklich aktiviert werden:

```text
NAVIMOW_EXPERIMENTAL_LOCATION_FIELDS=true
```

Der Standard ist `false`. Bei Aktivierung erscheinen ausschließlich unter
`<base>/<device>/experimental/location/` retained Roh- und Messwerte für `type`, Boundary,
Progress, `action`/`subAction`, mögliche Flächenwerte und `partitionIds`. Der stabile Vertrag unter
`<base>/<device>/location/` enthält inzwischen zusätzlich `type`, Boundary, Progress, `action` und
`partitionIds`; sie werden experimentell nur noch mit derselben Normalisierung gespiegelt. Es
werden keine weiteren Cloud-Topics abonniert.

Dieser Vertrag ist **nicht stabil**, nur für Protokollforschung und Tests gedacht und kann sich
ohne Major-Version ändern. Numerische Zustände werden nicht interpretiert; Einheiten und
Resetverhalten werden nicht behauptet. Details, Feldstatistik und die vollständigen Topicnamen
stehen in [experimental-location-fields.md](docs/experimental-location-fields.md).

### Qualitätsprüfung

```bash
pytest
ruff check .
ruff format --check .
mypy src
```

Tests verwenden ausschließlich Fakes und Mocks. Sie kontaktieren niemals die live Segway Cloud. Technische Herleitung und noch offene OAuth-Fragen stehen in [docs/upstream-analysis.md](docs/upstream-analysis.md) und [docs/architecture-proposal.md](docs/architecture-proposal.md).

## Bekannte Einschränkungen

- Der Browser-OAuth-Flow und beliebige localhost-Redirect-URIs sind experimentell.
- Die allgemeine Gültigkeit der FRA-Endpunkte ist nicht belegt; es gibt keine Regionsautomatik.
- Ein externer Env-Token kann nicht automatisch erneuert werden.
- Location-Felder beruhen teilweise auf Community-Beobachtung und praktischer Verifikation.
- Es gibt weder MQTT Discovery für Home Assistant noch Steuerfunktionen.
- Das mitgelieferte Compose startet keinen MQTT-Broker und mountet keine Tokendatei automatisch.

## Roadmap

- Erstes öffentliches Feedback zu Installation, Modellen und Regionen sammeln
- Stabilität, Datenschutz und dokumentierte read-only Telemetrie weiter verbessern
- Home-Assistant-MQTT-Discovery erst nach stabilem Entitätsvertrag prüfen
- Steuerfunktionen nur in einem späteren, getrennt geprüften Meilenstein erwägen

## Contributing

Beiträge sind willkommen. Bitte zuerst [AGENTS.md](AGENTS.md) lesen, Referenz-Repositories niemals
ändern und unbekanntes Cloudverhalten nicht erraten. Änderungen sollten klein bleiben und durch
`pytest`, Ruff und mypy abgesichert sein. Pull Requests beschreiben Motivation, Tests,
Dokumentationsauswirkungen und bei MQTT-Vertragsänderungen die Rückwärtskompatibilität.

## Security

Keine Schwachstellen, Tokens oder Rohpayloads in öffentlichen Issues posten. Der vertrauliche
Meldeweg und unterstützte Versionen stehen in [SECURITY.md](SECURITY.md).

## Lizenz

Dieses Projekt steht unter der [MIT License](LICENSE).
