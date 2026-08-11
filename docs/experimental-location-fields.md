# Experimentelle Location-Felder

## Status und Abgrenzung

Diese Felder sind reine Beobachtungen aus vorhandenen Cloud-MQTT-Location-Payloads. Ein Teil ist
inzwischen zusätzlich Bestandteil des stabilen Rohwertvertrags. Die Spiegelung unter
`experimental/location` bleibt dennoch nicht stabil und kann sich ohne Major-Version ändern. Die
Bridge veröffentlicht diese Spiegelung nur mit
`NAVIMOW_EXPERIMENTAL_LOCATION_FIELDS=true`. Es entstehen weder zusätzliche Cloud-Subscriptions
noch Steuerpfade.

Datengrundlage ist inzwischen ein Recorderbestand mit mehr als 19.000 Location-Samples von zwei
Geräten.

## Beobachtete Felder

| Upstream-Feld | MQTT-Suffix | Typ und Bereich | Häufigkeit | Geräte | Unsicherheit |
|---|---|---|---:|---:|---|
| `type` | `type_raw` | Integer, 1–4 | 19.444 | 2 | stabiler Rohwert; Semantik unbekannt |
| `currentMowBoundary` | `current_mow_boundary` | Integer, 0–28 | 1.357 | 2 | stabiler Rohwert; mögliche Arbeits-/Flächen-ID, Bedeutung nicht belegt |
| `currentMowProgress` | `current_mow_progress` | Integer beobachtet, 0–10.000 | 1.357 | 2 | stabiler Rohwert; Bedeutung und Einheit nicht belegt |
| `action` | `action_raw` | Integer, -1, 5, 8 | 1.357 | 2 | stabiler Rohwert; Semantik unbekannt |
| `subAction` | `sub_action_raw` | Integer, nur 6 | 22 | 1 | Numerischer interner Zustand; Semantik unbekannt |
| `mowingWeekArea` | `mowing_week_area` | numerischer String, 0–3.213,17 | 1.357 | 2 | stabil übernommen; Einheit nicht ausreichend belegt |
| `subtotalArea` | `subtotal_area` | numerischer String, 0,84–533,86 | 1.357 | 2 | stabil übernommen; Einheit nicht ausreichend belegt |
| `partitionIds` | `partition_ids` | Integer-Arrays | 69 | 2 | stabil übernommen; interne Flächen-IDs |

Die Spiegelung aller Tabellenfelder hat den Status **experimentell**. `type`, Boundary, Progress,
Action, `mowingWeekArea`, `subtotalArea` und Partition-IDs sind zugleich im stabilen
Location-Vertrag verfügbar. Numerische Strings werden nur bei endlichem,
passendem Zahlenwert konvertiert. `partitionIds` behält die Upstream-Reihenfolge und wird als
kompaktes JSON-Array ausgegeben. Boolesche, nicht endliche und nicht numerische Werte werden nicht
übernommen. Fehlende oder ungültige Felder löschen mangels belegtem Upstream-Löschsignal keinen
retained Wert und erzeugen niemals einen künstlichen Nullwert.

`mapWorkPosition`, `mowStartType` und `taskDelay` werden ausdrücklich nicht veröffentlicht.

Praktisch verifiziert, jedoch nicht offiziell durch Segway dokumentiert, sind die Bedeutungen
„gemähte Fläche in der vergangenen Woche“ (`mowingWeekArea`), „zuletzt gemähte Fläche“
(`subtotalArea`) und „zu mähende Flächen bei einem manuellen Mähvorgang mit ‚Jetzt mähen‘ und
‚Mähablauf anpassen‘“ (`partitionIds`). Eine Einheit der Flächenwerte ist nicht ausreichend belegt.

## Lokaler Opt-in-Vertrag

Alle experimentellen Topics sind retained:

```text
navimow2mqtt/<device>/experimental/location/type_raw
navimow2mqtt/<device>/experimental/location/current_mow_boundary
navimow2mqtt/<device>/experimental/location/current_mow_progress
navimow2mqtt/<device>/experimental/location/action_raw
navimow2mqtt/<device>/experimental/location/sub_action_raw
navimow2mqtt/<device>/experimental/location/mowing_week_area
navimow2mqtt/<device>/experimental/location/subtotal_area
navimow2mqtt/<device>/experimental/location/partition_ids
navimow2mqtt/<device>/experimental/location/status
```

Das separate Statusdokument verwendet `schema_version: 1`, lokale UTC-Empfangszeit und
`source: cloud_mqtt`. Nicht bekannte Werte stehen dort auf `null`; skalare Topics werden nur für
vorhandene gültige Cachewerte veröffentlicht. Die übernommenen stabilen Werte gelangen mit
identischer gemeinsamer Normalisierung auch in das stabile `location/status`. MQTT2-/FHEM-Mappings können daraus beispielsweise `typeRaw`,
`currentMowBoundary`, `currentMowProgress`, `actionRaw`, `subActionRaw`, `mowingWeekArea`,
`subtotalArea` und `partitionIds` bilden; im Python-Code existiert keine FHEM-Sonderlogik.
