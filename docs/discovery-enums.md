# Discovery: Enum-Kandidaten

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-08-09T17:28:29.938000Z`
- Analysierte Dateien: 20752
- Zeitraum: 2026-08-07T07:59:21.728000Z bis 2026-08-09T17:28:29.938000Z
- Geräte: 2
- Analyzer-Version: `0.1.0`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Heuristik: mindestens drei Beobachtungen, höchstens zwölf Werte,
geringe Kardinalität; kontinuierliche Messfelder werden ausgeschlossen.
Bedeutungen werden nicht abgeleitet.

## `location.action`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:48.725000Z bis 2026-08-09T08:38:28.259000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `-1` | 546 |
| `5` | 561 |
| `8` | 250 |

## `location.currentMowBoundary`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:48.725000Z bis 2026-08-09T08:38:28.259000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `0` | 2 |
| `1` | 193 |
| `12` | 99 |
| `13` | 163 |
| `14` | 285 |
| `17` | 97 |
| `18` | 75 |
| `2` | 100 |
| `24` | 143 |
| `26` | 56 |
| `27` | 42 |
| `28` | 102 |

## `location.mowStartType`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:48.725000Z bis 2026-08-09T08:38:28.259000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `0` | 1164 |
| `1` | 193 |

## `location.partitionIds[]`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:14.070000Z bis 2026-08-09T08:36:25.025000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `1` | 40 |
| `13` | 40 |
| `14` | 57 |
| `24` | 40 |
| `26` | 12 |
| `28` | 12 |

## `location.subAction`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:48.725000Z bis 2026-08-09T08:09:26.113000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `6` | 250 |

## `location.taskDelay`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:12.747000Z bis 2026-08-09T12:00:46.843000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `false` | 64 |
| `true` | 3 |

## `location.type`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:12.747000Z bis 2026-08-09T17:28:29.938000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `1` | 17347 |
| `2` | 1357 |
| `3` | 673 |
| `4` | 67 |

## `location.vehicleState`

Kanal: `location` · Zeitraum: 2026-08-07T13:09:13.698000Z bis 2026-08-09T17:28:29.938000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `1` | 720 |
| `2` | 110 |
| `3` | 209 |
| `4` | 15399 |
| `5` | 898 |
| `6` | 11 |

## `state.device_id`

Kanal: `state` · Zeitraum: 2026-08-07T07:59:21.728000Z bis 2026-08-09T16:50:44.833000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `<identifier-redacted>` | 1077 |
| `<identifier-redacted>` | 231 |

## `state.state`

Kanal: `state` · Zeitraum: 2026-08-07T07:59:21.728000Z bis 2026-08-09T16:50:44.833000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `"Self-Checking"` | 5 |
| `"isDocked"` | 596 |
| `"isDocking"` | 69 |
| `"isIdel"` | 44 |
| `"isLifted"` | 1 |
| `"isPaused"` | 28 |
| `"isRunning"` | 565 |
