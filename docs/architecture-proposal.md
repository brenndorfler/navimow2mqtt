# Architekturvorschlag für den lesenden Meilenstein

## Umfang

Meilenstein 1 ist eine ausschließlich lesende Brücke zwischen Segway Cloud und einem lokalen MQTT-Broker unter Kontrolle des Benutzers. Veröffentlicht werden Verfügbarkeit, normalisierter Mäherzustand, Batteriestand und ein retained JSON-Statusdokument. Es gibt weder eine Command-Subscription noch Aufrufe von SDK-Steuerfunktionen.

Der Vorschlag verwendet nur die in [upstream-analysis.md](upstream-analysis.md) belegten Eigenschaften. Vorgeschlagene lokale Module und Payloads sind Projektentscheidungen und keine Aussagen über undokumentierte Segway-APIs.

## Komponentengrenzen

```text
Umgebung/.env
      │
      ▼
Konfiguration ──► OAuth-Session ──► Segway-REST-Adapter ──► Geräteregistratur
                         │                    │                    │
                         └────────────────────┴────► Cloud-MQTT-Adapter
                                                             │
                                                             ▼
                                                Normalisierung/Cache
                                                             │
                                                             ▼
                                                Lokaler MQTT-Publisher
```

- **Konfiguration:** validiert Umgebungsvariablen, Timeouts, Topicpräfix und lokale Brokerdaten. Geheimnisse erscheinen weder in Logs noch in Repräsentationen.
- **OAuth-Session:** besitzt Access-/Refresh-Tokens und liefert aktuelle Bearer-Credentials. Sie darf nicht von Home Assistant abhängen.
- **Segway-REST-Adapter:** bietet nur die quellbelegten Leseoperationen für Geräteerkennung, MQTT-Verbindungsdaten und Status-Fallback.
- **Cloud-MQTT-Adapter:** besitzt TLS-/WebSocket-Aufbau, explizite Downlink-Subscriptions pro Gerät, Credentialaustausch, Reconnect-Backoff und Shutdown.
- **Geräteregistratur:** akzeptiert ausschließlich erkannte Geräte und bildet stabile, validierte IDs auf lokale Topicsegmente ab.
- **Normalisierung/Cache:** verarbeitet Events je Gerät geordnet, bewahrt sichere Rohwerte auf und erzeugt einen stabilen internen Snapshot.
- **Optionaler RAW-Recorder:** beobachtet die drei offiziell belegten Cloud-MQTT-Kanäle und den
  zusätzlich durch ioBroker.navimow beobachteten Location-Kanal vor der
  SDK-Normalisierung, redigiert Credentialfelder und schreibt private, täglich getrennte
  JSON-Dateien. Er verändert weder Callbackreihenfolge noch lokalen MQTT-Vertrag.
- **Lokaler MQTT-Publisher:** ist vollständig von Segways MQTT-Verbindung getrennt und kennt als einzige Komponente den öffentlichen lokalen Topicvertrag.

## Experimentelle Authentifizierung

Der Browser-Login bildet experimentell den von NavimowHA verwendeten Authorization-Code-Flow
mit dessen festen OAuth-Konstanten und dem Standardformular von Home Assistants
`LocalOAuth2Implementation` ab. Er verarbeitet keine Benutzernamen oder Passwörter. Scope, PKCE,
dynamische Regionswahl und automatische alternative Tokenrequests werden weiterhin nicht
erfunden. Die Akzeptanz beliebiger localhost-Redirect-URIs und die reale Tokenstruktur sind noch
nicht bestätigt; Details stehen in [oauth-open-questions.md](oauth-open-questions.md).

Die Bridge bevorzugt einen expliziten Env-Token, danach eine konfigurierte private Tokendatei und
zuletzt `~/.config/navimow2mqtt/token.json`. Im Fake-Modus wird keine Tokenquelle gelesen. Die
Tokenablage ist symlink-sicher und zugriffsgeschützt. Ein gelesener Refresh-Token bleibt erhalten,
und wird über denselben offiziellen Token-Endpunkt mit dem von Home Assistants
`LocalOAuth2Implementation` verwendeten Refresh-Formular eingesetzt. `expires_at` hat Vorrang;
sonst gilt `obtained_at + expires_in`. Innerhalb der lokalen, standardmäßig 300 Sekunden großen
Sicherheitsmarge wird vor Cloudzugriffen erneuert. Fehlende Refreshdaten oder ein gescheiterter
notwendiger Refresh führen zu `auth_required`. REST- und Cloud-MQTT-Komponenten erhalten nur den
aktuellen Access-Token; allein der serialisierte Tokenprovider besitzt die Persistenz.

## Startreihenfolge

1. Konfiguration vor jeglicher Netzwerkaktivität validieren.
2. Den dokumentierten OAuth-Prozess laden/abschließen und einen gültigen Access-Token beziehen.
3. Mäher über die quellbelegte Gerätelistenoperation erkennen.
4. Cloud-MQTT-Verbindungsdaten über die quellbelegte MQTT-Info-Operation abrufen.
5. Einen Cloud-MQTT-Client pro Account verbinden und `state`, `event`, `attributes` sowie den
   zusätzlich beobachteten Kanal `location` explizit für jede erkannte ID abonnieren. Im
   Normalbetrieb keinen Wildcard-Fallback verwenden.
6. Den lokalen Broker mit Last Will für die Bridge-Verfügbarkeit verbinden.
7. State-/Attribute-/Event-Verarbeitung registrieren, bevor der Start als abgeschlossen gilt.
8. Ein kurzes, konfiguriertes MQTT-Initialfenster abwarten und anschließend für Geräte ohne gültigen Zustand den HTTP-Status abrufen. Dies ist lokale Policy; NavimowHA lässt stattdessen den sofortigen ersten Coordinator-Refresh den Fallback auslösen.
9. Initiale retained Snapshots veröffentlichen und erst dann den Dienst als healthy melden.

Das MQTT-Initialfenster vermeidet einen unnötigen REST-Aufruf, ohne das Eintreffen eines Cloud-Events vorauszusetzen. Seine Dauer ist **undokumentiert und muss konfigurierbar sein**; sie ist kein Segway-Protokollwert.

## Normalisiertes Modell

Jeder Gerätesnapshot enthält:

| Feld | Interne Bedeutung |
|---|---|
| `device_id` | validierte ID aus der Geräteerkennung |
| `availability` | `online`, `offline` oder `unknown` mit ausdrücklicher Ursache/Quelle |
| `state` | dokumentierter lokaler kanonischer Wert; unbekannte Rohwerte werden `unknown` |
| `battery` | Ganzzahl 0–100 oder `null`, falls fehlend/ungültig |
| `updated_at` | Empfangszeit der Bridge in UTC |
| `source` | `cloud_mqtt` oder `cloud_http` |
| `raw_state` | optionaler unbekannter/originaler Upstream-Zustand |

Die im Upstream belegten State-Zuordnungen können übernommen werden; das Ergebnis wird jedoch gegen das lokale Enum validiert. Anders als `_extract_battery_value()` muss ein fehlender Batteriewert `null` bleiben und darf nicht zu null Prozent werden. Boolean-, nicht numerische und außerhalb 0–100 liegende Werte werden verworfen. Dies ist eine bewusste lokale Korrektheitsregel.

Verfügbarkeit besitzt zwei Ebenen:

- **Bridge-/Cloud-Verfügbarkeit:** aus der authentifizierten Cloud-MQTT-Verbindung.
- **Mäheraktualität:** aus dem Alter des letzten gültigen State-/Attribute-Events oder HTTP-Ergebnisses dieses Geräts.

Die Quellen belegen nicht, dass Stille einen offline befindlichen Mäher bedeutet. Nach Ablauf des Aktualitätslimits gilt deshalb `unknown`, sofern kein ausdrückliches, dokumentiertes Upstream-Feld `offline` belegt. Der Timeout ist lokale Konfiguration und wird als solche gekennzeichnet.

## Lokaler MQTT-Vertrag

Für einen validierten, topicsicheren Geräteschlüssel:

```text
navimow2mqtt/<device>/availability
navimow2mqtt/<device>/state
navimow2mqtt/<device>/battery
navimow2mqtt/<device>/status
navimow2mqtt/<device>/location/x
navimow2mqtt/<device>/location/y
navimow2mqtt/<device>/location/theta
navimow2mqtt/<device>/location/mowing_percentage
navimow2mqtt/<device>/location/vehicle_state_raw
navimow2mqtt/<device>/location/current_mow_boundary
navimow2mqtt/<device>/location/current_mow_progress
navimow2mqtt/<device>/location/partition_ids
navimow2mqtt/<device>/location/action_raw
navimow2mqtt/<device>/location/type_raw
navimow2mqtt/<device>/location/status
navimow2mqtt/<device>/location/boundary_transition
```

Alle skalaren Location-Topics und `location/status` sind retained. `boundary_transition` ist als
lokal abgeleitetes Ereignis ausdrücklich nicht retained. Location-Skalare werden nur bei gültigem
Wert veröffentlicht. Fehlende
oder ungültige Felder bewahren den letzten gültigen Cachewert; weil kein eindeutiges
Upstream-Löschsignal belegt ist, löscht die Bridge retained Location-Skalare nicht.
`location/status` ist ein separates versioniertes JSON. X/Y sind relative Koordinaten, nicht GPS;
`vehicle_state_raw` bleibt uninterpretiert. Der bestehende allgemeine Status bleibt unverändert.
Location akzeptiert als einziger Kanal sowohl ein JSON-Objekt als auch ein Array von Objekten.
Arrayelemente werden geordnet verarbeitet; Nicht-Objekte werden einzeln verworfen und der letzte
gültige Punkt bildet den aktuellen Location-Snapshot. Der Recorder bewahrt dagegen die gesamte
empfangene Arraystruktur. Analyzer-Statistiken unterscheiden MQTT-Payloads und Location-Samples.

Boundary, Progress, Partition-IDs, Action und Type werden als stabile, aber semantisch
uninterpretierte Rohwerte in demselben Location-Snapshot geführt. Das Statusschema bleibt bei
Version 1 und wird nur additiv erweitert. Der Cache ermittelt einen Boundary-Wechsel atomar mit
der geordneten Aktualisierung: Der erste Wert und Wiederholungen erzeugen kein Ereignis, ältere
Samples werden verworfen. Aus der Änderung wird weder Kausalität noch Flächenbedeutung abgeleitet.

Die lokale MQTT-Verbindung setzt einen retained Last Will, der Bridge-/Geräteverfügbarkeit bei unkontrolliertem Verbindungsverlust auf offline setzt. Beim regulären Shutdown wird offline ausdrücklich vor dem Disconnect veröffentlicht. Ein Gerät wird lokal erst online gemeldet, wenn der lokale Publisher bereit und eine gültige Cloud-Session vorhanden ist; die Aktualität des Mähers bleibt im JSON getrennt sichtbar.

In Meilenstein 1 existiert kein `command`-Topic. Der Dienst abonniert keine beliebigen lokalen Topics und leitet MQTT-Eingaben niemals an Shell, Evaluation, REST oder Cloud-MQTT weiter.

## Zustandsautomat für Refresh und Reconnect

```text
CONNECTED
   │ Cloud-Disconnect
   ▼
REFRESHING_CREDENTIALS ── definitiver Authfehler ──► AUTH_REQUIRED
   │ Erfolg
   ▼
RECONNECTING ── Erfolg ──► CONNECTED
   │ transienter Fehler
   └──── begrenzter exponentieller Backoff mit Jitter ────┘
```

Ein Lock pro Account verhindert parallele Token-/MQTT-Credential-Refreshes bei Disconnect-Stürmen. Die in NavimowHA sichtbare Reihenfolge wird beibehalten: OAuth validieren/erneuern, REST-Bearer-Token aktualisieren, neue MQTT-Daten holen, den getrennten Paho-Client mit neuen WebSocket-Headern/Credentials neu aufbauen, reconnecten und erneut abonnieren. Eine gesunde Verbindung wird nicht allein wegen einer OAuth-Rotation getrennt; der Upstream verschiebt neue WebSocket-Header bewusst bis zum nächsten Connect.

Die beobachtete Access-Token-Laufzeit von 3600 Sekunden stammt aus der lokalen Tokendatei und
wird nicht als universelle Serverkonstante eingebaut. Die Ablaufwerte der jeweiligen Datei und
die lokale Refreshmarge bestimmen den Zeitpunkt. Ein Lock serialisiert parallele Refreshversuche;
ein REST-401 erlaubt genau einen Refresh und einen Retry. Fehlgeschlagene Credential-Info-Aufrufe
bleiben mit begrenztem Backoff wiederholbar. Beim Shutdown wird vor dem Disconnect ein
Stopping-Flag gesetzt, damit Callbacks keinen Refresh starten.

## HTTP-Fallback

HTTP-Status wird nur verwendet, wenn ein Gerät keinen initialen Zustand besitzt oder sein Cloud-MQTT-State veraltet ist. Der Fallback wird je Account/Gerät gedrosselt und parallele identische Requests werden zusammengeführt. Stale- und Mindestabrufintervalle sind lokale Einstellungen; NavimowHAs 300 bzw. 3600 Sekunden sind Integrationspolicy und keine belegte Servervorgabe.

HTTP-Ergebnisse durchlaufen dieselbe Normalisierung und Veröffentlichung wie MQTT. Ein fehlgeschlagener Fallback bewahrt den letzten bekannten Snapshot, markiert ihn als veraltet und zeigt degradierten Zustand, statt bekannte Daten durch erfundene Defaults zu ersetzen.

## Sicherheit, Lebenszyklus und Beobachtbarkeit

- Explizite DNS-, Connect-, Read- und Gesamttimeouts sowie begrenzte Payloadgrößen.
- TLS für Segway-WebSocket-Endpunkte; TLS und Authentifizierung für den lokalen Broker müssen unterstützt werden.
- Tokens, MQTT-Passwörter, Accountkennungen und Geräte-IDs in Logs maskieren; im Normalbetrieb keine vollständigen Upstream-Payloads protokollieren.
- Strukturierte Logevents für Authzustand, Discovery-Anzahl, Connect/Disconnect, Subscription, verworfene Payloads und Publishfehler.
- HTTP-Session und beide MQTT-Clients ausdrücklich besitzen und schließen. Nicht auf `MowerAPI.__del__()` verlassen; die Methode schließt nichts.
- Health getrennt für Konfiguration, lokalen Broker, OAuth, REST, Cloud-MQTT und Datenaktualität darstellen. Bei transientem Cloudausfall darf Docker alive-but-degraded bleiben, während retained Availability den Ausfall meldet.

## Verifikation vor Steuerfunktionen

Unit-Tests decken Config-Redaction, topicsichere IDs, exaktes Cloud-Topicparsing, alle quellbelegten State-Aliase, unbekannte Zustände, beide Batterieformate, ungültige/außerhalb des Bereichs liegende Batterie, retained lokale Payloads, JSON-Schemaversion und Last-Will-Konfiguration ab.

Asynchrone Tests verwenden ausschließlich gemocktes HTTP und einen isolierten lokalen Broker/Fake, niemals die live Segway Cloud. Abgedeckt werden mehrere Geräte, vertauschte Nachrichtenreihenfolge, ungültiges/zu großes JSON, Disconnect-Stürme, erfolgreicher/fehlgeschlagener Tokenrefresh, Credentialaustausch, Resubscription, initialer HTTP-Fallback, Drosselung, regulärer Shutdown sowie lokaler Broker-Reconnect mit erneuter retained Veröffentlichung.

Meilenstein 1 ist erst abgeschlossen, wenn kein Codepfad einen Mäherbefehl senden kann und lesender Vertrag, Unsicherheiten sowie Recovery-Verhalten dokumentiert und getestet sind.
