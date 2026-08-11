# MQTT-Payloads

> Automatisch aus lokalen Beobachtungen erzeugt. Beschreibungen mit „Unbekannt“
> sind keine Protokollannahmen. Rohdaten können gerätebezogene Informationen enthalten.

# State

## Beispielpayload

```json
{
  "battery": 77,
  "device_id": "<identifier-redacted>",
  "state": "isDocked",
  "timestamp": 1786089561710
}
```

## Felder

| Feld | Typ | Beobachtet | Beschreibung | Normalisiert |
|---|---|---:|---|---|
| `battery` | integer | 581x; ändert sich häufig; Min/Max 9..100 | Direkt beobachteter Batteriewert. | battery |
| `device_id` | string | 581x; nie geändert (je Gerät); Wert redigiert | ⚠ Gerätekennung; nicht zur Veröffentlichung bestimmt. | nein |
| `state` | string | 581x; ändert sich gelegentlich; Werte: "isDocked", "isRunning", "isDocking", "isPaused", "isIdel" | Beobachteter Rohzustand. | state |
| `timestamp` | integer | 581x; ändert sich häufig; Min/Max 1786089561710..1786135834687 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |

# Attributes

## Beispielpayload

Noch keine Beobachtung vorhanden.

## Felder

| Feld | Typ | Beobachtet | Beschreibung | Normalisiert |
|---|---|---:|---|---|
| — | — | 0x | Noch keine Beobachtung. | nein |

# Event

## Beispielpayload

Noch keine Beobachtung vorhanden.

## Felder

| Feld | Typ | Beobachtet | Beschreibung | Normalisiert |
|---|---|---:|---|---|
| — | — | 0x | Noch keine Beobachtung. | nein |

# Location

## Beispielpayload

```json
[
  {
    "taskDelay": false,
    "type": 4
  }
]
```

## Felder

| Feld | Typ | Beobachtet | Beschreibung | Normalisiert |
|---|---|---:|---|---|
| `action` | integer | 62x; ändert sich gelegentlich; Min/Max -1..8 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `currentMowBoundary` | integer | 62x; ändert sich gelegentlich; Min/Max 14..17 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `currentMowProgress` | integer | 62x; ändert sich häufig; Min/Max 109..4820 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `mapWorkPosition` | string | 62x; ändert sich häufig | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `mowStartType` | integer | 62x; nie geändert; Min/Max 1..1 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `mowingPercentage` | integer | 62x; ändert sich häufig; Min/Max 1..48 | Beobachteter Mähfortschritt. | location.mowing_percentage |
| `mowingWeekArea` | string | 62x; ändert sich häufig | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `partitionIds` | array | 17x; nie geändert | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `partitionIds[]` | integer | 17x; nie geändert; Min/Max 14..14 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `postureTheta` | string | 1812x; ändert sich häufig | Beobachteter Ausrichtungswinkel ohne Umrechnung. | location.theta |
| `postureX` | string | 1812x; ändert sich häufig | Beobachtete lokale/relative X-Koordinate. | location.x |
| `postureY` | string | 1812x; ändert sich häufig | Beobachtete lokale/relative Y-Koordinate. | location.y |
| `subAction` | integer | 22x; nie geändert; Min/Max 6..6 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `subtotalArea` | string | 62x; ändert sich häufig | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `taskDelay` | boolean | 34x; nie geändert; Werte: false | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `time` | integer | 2006x; ändert sich häufig; Min/Max 1786108152433..1786136607231 | Beobachtetes Zeitfeld; Semantik nicht belegt. | location.upstream_time |
| `type` | integer | 2040x; ändert sich gelegentlich; Min/Max 1..4 | ⚠ Unbekannt; Bedeutung nicht belegt. | nein |
| `vehicleState` | integer | 1812x; ändert sich gelegentlich; Min/Max 1..6 | Uninterpretierter beobachteter Rohwert. | location.vehicle_state_raw |
