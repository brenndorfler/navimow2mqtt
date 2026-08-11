# Discovery: Änderungsverhalten

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-08-09T17:28:29.938000Z`
- Analysierte Dateien: 20752
- Zeitraum: 2026-08-07T07:59:21.728000Z bis 2026-08-09T17:28:29.938000Z
- Geräte: 2
- Analyzer-Version: `0.1.0`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

| Feldpfad | Einordnung | Änderungsrate | Wiederholungsrate | Verschieden | Mittlere Zeit zwischen Änderungen |
|---|---|---:|---:|---:|---:|
| `location.action` | selten geändert | 0.411 | 0.589 | 3 | 428.141 s |
| `location.currentMowBoundary` | selten geändert | 0.019 | 0.981 | 12 | 8887.107 s |
| `location.currentMowProgress` | kontinuierlich | 1.000 | 0.000 | 1213 | 176.090 s |
| `location.mapWorkPosition` | häufig geändert | 1.000 | 0.000 | 1347 | 176.090 s |
| `location.mowStartType` | selten geändert | 0.002 | 0.998 | 2 | 44093.767 s |
| `location.mowingPercentage` | selten geändert | 0.301 | 0.699 | 98 | 585.508 s |
| `location.mowingWeekArea` | kontinuierlich | 0.999 | 0.001 | 1351 | 176.350 s |
| `location.partitionIds` | selten geändert | 0.015 | 0.985 | 3 | — |
| `location.partitionIds[]` | häufig geändert | 0.920 | 0.080 | 6 | 527.587 s |
| `location.postureTheta` | häufig geändert | 0.960 | 0.040 | 5188 | 22.416 s |
| `location.postureX` | häufig geändert | 0.798 | 0.202 | 7977 | 20.261 s |
| `location.postureY` | kontinuierlich | 0.842 | 0.158 | 9067 | 25.036 s |
| `location.subAction` | konstant | 0.000 | 1.000 | 1 | — |
| `location.subtotalArea` | kontinuierlich | 0.999 | 0.001 | 1293 | 176.220 s |
| `location.taskDelay` | selten geändert | 0.077 | 0.923 | 2 | 21598.218 s |
| `location.time` | kontinuierlich | 0.994 | 0.006 | 19265 | 19.413 s |
| `location.type` | selten geändert | 0.208 | 0.792 | 4 | 92.730 s |
| `location.vehicleState` | selten geändert | 0.007 | 0.993 | 6 | 1975.937 s |
| `state.battery` | häufig geändert | 0.711 | 0.289 | 93 | 367.204 s |
| `state.device_id` | selten geändert | 0.000 | 1.000 | 2 | — |
| `state.state` | selten geändert | 0.100 | 0.900 | 7 | 2620.404 s |
| `state.timestamp` | kontinuierlich | 0.999 | 0.001 | 1243 | 312.082 s |
