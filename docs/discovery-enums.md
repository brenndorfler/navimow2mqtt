# Discovery: Enum-Kandidaten

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-09-08T19:16:48.432000Z`
- Analysierte Dateien: 369263
- Zeitraum: 2026-08-10T22:45:04.141000Z bis 2026-09-08T19:16:48.432000Z
- Geräte: 2
- Analyzer-Version: `0.6.2`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Heuristik: mindestens drei Beobachtungen, höchstens zwölf Werte,
geringe Kardinalität; kontinuierliche Messfelder werden ausgeschlossen.
Bedeutungen werden nicht abgeleitet.

## `location.action`

Kanal: `location` · Zeitraum: 2026-08-11T05:00:35.541000Z bis 2026-09-08T09:37:25.894000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `-1` | 9684 |
| `5` | 11604 |
| `8` | 4672 |

## `location.mowStartType`

Kanal: `location` · Zeitraum: 2026-08-11T05:00:35.541000Z bis 2026-09-08T09:37:25.894000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `0` | 24540 |
| `1` | 1420 |

## `location.partitionIds[]`

Kanal: `location` · Zeitraum: 2026-08-11T06:59:36.717000Z bis 2026-09-08T09:34:08.995000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `1` | 392 |
| `12` | 74 |
| `13` | 392 |
| `14` | 1918 |
| `17` | 1500 |
| `18` | 1548 |
| `2` | 1552 |
| `24` | 392 |
| `26` | 1548 |
| `27` | 273 |
| `28` | 1522 |
| `58` | 313 |

## `location.subAction`

Kanal: `location` · Zeitraum: 2026-08-11T05:02:15.592000Z bis 2026-09-08T09:13:56.623000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `6` | 4672 |

## `location.taskDelay`

Kanal: `location` · Zeitraum: 2026-08-11T02:50:12.601000Z bis 2026-09-08T16:59:51.384000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `false` | 9050 |
| `true` | 56 |

## `location.type`

Kanal: `location` · Zeitraum: 2026-08-10T22:45:04.141000Z bis 2026-09-08T19:16:48.432000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `1` | 308707 |
| `2` | 25960 |
| `3` | 10501 |
| `4` | 9119 |

## `location.vehicleState`

Kanal: `location` · Zeitraum: 2026-08-10T22:45:04.141000Z bis 2026-09-08T19:16:48.432000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `1` | 10996 |
| `2` | 1414 |
| `3` | 165 |
| `4` | 291107 |
| `5` | 4985 |
| `6` | 40 |
| `8` | 5 |

## `state.device_id`

Kanal: `state` · Zeitraum: 2026-08-10T22:50:25.554000Z bis 2026-09-08T18:48:24.042000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `<identifier-redacted>` | 11467 |
| `<identifier-redacted>` | 3513 |

## `state.state`

Kanal: `state` · Zeitraum: 2026-08-10T22:50:25.554000Z bis 2026-09-08T18:48:24.042000Z · Geräte: device-566d39a2c4, device-236dbf67bd

| Wert | Häufigkeit |
|---|---:|
| `"Error"` | 10 |
| `"Self-Checking"` | 83 |
| `"inSoftwareUpdate"` | 13 |
| `"isDocked"` | 7482 |
| `"isDocking"` | 364 |
| `"isIdel"` | 212 |
| `"isLifted"` | 49 |
| `"isMapping"` | 80 |
| `"isPaused"` | 17 |
| `"isRunning"` | 6670 |
