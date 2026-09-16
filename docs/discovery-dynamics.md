# Discovery: Änderungsverhalten

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-09-08T19:16:48.432000Z`
- Analysierte Dateien: 369263
- Zeitraum: 2026-08-10T22:45:04.141000Z bis 2026-09-08T19:16:48.432000Z
- Geräte: 2
- Analyzer-Version: `0.6.2`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

| Feldpfad | Einordnung | Änderungsrate | Wiederholungsrate | Verschieden | Mittlere Zeit zwischen Änderungen |
|---|---|---:|---:|---:|---:|
| `location.action` | selten geändert | 0.439 | 0.561 | 3 | 427.101 s |
| `location.currentMowBoundary` | selten geändert | 0.016 | 0.984 | 13 | 11982.999 s |
| `location.currentMowProgress` | häufig geändert | 0.999 | 0.001 | 8234 | 187.570 s |
| `location.mapWorkPosition` | häufig geändert | 0.999 | 0.001 | 22899 | 187.476 s |
| `location.mowStartType` | selten geändert | 0.001 | 0.999 | 2 | 150624.733 s |
| `location.mowingPercentage` | selten geändert | 0.164 | 0.836 | 101 | 1139.478 s |
| `location.mowingWeekArea` | kontinuierlich | 0.995 | 0.005 | 24501 | 188.290 s |
| `location.partitionIds` | selten geändert | 0.008 | 0.992 | 9 | 194183.887 s |
| `location.partitionIds[]` | häufig geändert | 0.994 | 0.006 | 12 | 410.538 s |
| `location.postureTheta` | häufig geändert | 0.978 | 0.022 | 6284 | 16.510 s |
| `location.postureX` | häufig geändert | 0.827 | 0.173 | 21662 | 19.283 s |
| `location.postureY` | häufig geändert | 0.830 | 0.170 | 46913 | 19.385 s |
| `location.subAction` | konstant | 0.000 | 1.000 | 1 | — |
| `location.subtotalArea` | kontinuierlich | 0.998 | 0.002 | 13822 | 187.744 s |
| `location.taskDelay` | selten geändert | 0.008 | 0.992 | 2 | 33634.313 s |
| `location.time` | kontinuierlich | 0.996 | 0.004 | 343764 | 14.502 s |
| `location.type` | selten geändert | 0.226 | 0.774 | 4 | 62.298 s |
| `location.vehicleState` | selten geändert | 0.002 | 0.998 | 7 | 7115.602 s |
| `state.battery` | häufig geändert | 0.786 | 0.214 | 96 | 413.580 s |
| `state.device_id` | selten geändert | 0.000 | 1.000 | 2 | — |
| `state.state` | selten geändert | 0.049 | 0.951 | 10 | 6636.666 s |
| `state.timestamp` | kontinuierlich | 0.999 | 0.001 | 14070 | 332.566 s |
