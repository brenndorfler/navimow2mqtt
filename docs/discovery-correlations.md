# Discovery: Zeitliche Korrelationen

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-08-09T17:28:29.938000Z`
- Analysierte Dateien: 20752
- Zeitraum: 2026-08-07T07:59:21.728000Z bis 2026-08-09T17:28:29.938000Z
- Geräte: 2
- Analyzer-Version: `0.1.0`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Zeitfenster: ±5 Sekunden. Die Treffer zeigen nur zeitliche Nähe, keine Kausalität.

| Zustand | Nahes Feld | Wert | Treffer | Abstand Min/Max | Geräte |
|---|---|---|---:|---:|---|
| `Self-Checking` | `location.type` | `3` | 2 | -0.214..+0.251 s | device-236dbf67bd |
| `Self-Checking` | `location.type` | `4` | 1 | -0.006..-0.006 s | device-236dbf67bd |
| `isDocked` | `location.type` | `1` | 116 | -4.983..+4.838 s | device-566d39a2c4, device-236dbf67bd |
| `isDocked` | `location.type` | `3` | 1 | +0.262..+0.262 s | device-236dbf67bd |
| `isDocked` | `location.type` | `4` | 12 | -2.634..+3.683 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `1` | 10 | +0.677..+4.838 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `2` | 52 | -4.073..+4.052 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `3` | 24 | -1.351..+3.318 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `5` | 30 | -4.983..-1.025 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.mowStartType` | `0` | 3 | -2.746..+0.078 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.mowStartType` | `1` | 6 | -3.779..-1.136 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `100` | 3 | -2.746..+0.078 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.mowingPercentage` | `16` | 1 | -1.690..-1.690 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `4` | 1 | -2.963..-2.963 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `42` | 1 | -3.779..-3.779 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `43` | 1 | -3.699..-3.699 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `44` | 1 | -0.728..-0.728 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `99` | 1 | -3.203..-3.203 s | device-566d39a2c4 |
| `isDocking` | `location.type` | `1` | 117 | -4.941..+4.869 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.type` | `2` | 9 | -3.779..+0.078 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.type` | `3` | 21 | -1.507..+2.538 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.type` | `4` | 18 | -2.695..-0.066 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.vehicleState` | `3` | 14 | -4.941..+4.459 s | device-566d39a2c4 |
| `isDocking` | `location.vehicleState` | `4` | 33 | -4.786..-0.582 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.vehicleState` | `5` | 70 | -3.189..+4.869 s | device-566d39a2c4, device-236dbf67bd |
| `isIdel` | `location.type` | `1` | 52 | -4.984..+2.469 s | device-566d39a2c4 |
| `isIdel` | `location.type` | `4` | 6 | -2.490..+1.065 s | device-566d39a2c4 |
| `isIdel` | `location.vehicleState` | `1` | 5 | +1.787..+2.469 s | device-566d39a2c4 |
| `isIdel` | `location.vehicleState` | `2` | 24 | -3.337..+1.007 s | device-566d39a2c4 |
| `isIdel` | `location.vehicleState` | `3` | 19 | -0.332..+0.128 s | device-566d39a2c4 |
| `isIdel` | `location.vehicleState` | `5` | 4 | -4.984..-3.057 s | device-566d39a2c4 |
| `isLifted` | `location.type` | `1` | 2 | -3.996..-1.417 s | device-236dbf67bd |
| `isLifted` | `location.type` | `4` | 2 | -0.008..+4.245 s | device-236dbf67bd |
| `isLifted` | `location.vehicleState` | `4` | 2 | -3.996..-1.417 s | device-236dbf67bd |
| `isPaused` | `location.mowStartType` | `1` | 1 | -4.757..-4.757 s | device-566d39a2c4 |
| `isPaused` | `location.mowingPercentage` | `34` | 1 | -4.757..-4.757 s | device-566d39a2c4 |
| `isPaused` | `location.type` | `1` | 40 | -4.814..+4.871 s | device-566d39a2c4 |
| `isPaused` | `location.type` | `2` | 1 | -4.757..-4.757 s | device-566d39a2c4 |
| `isPaused` | `location.vehicleState` | `3` | 23 | -4.814..+4.871 s | device-566d39a2c4 |
| `isPaused` | `location.vehicleState` | `4` | 7 | -4.600..-0.823 s | device-566d39a2c4 |
| `isPaused` | `location.vehicleState` | `5` | 10 | -4.176..-0.009 s | device-566d39a2c4 |
| `isRunning` | `location.mowStartType` | `0` | 1 | +0.024..+0.024 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `44` | 1 | +0.024..+0.024 s | device-566d39a2c4 |
| `isRunning` | `location.type` | `1` | 49 | -3.065..+4.640 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.type` | `2` | 1 | +0.024..+0.024 s | device-566d39a2c4 |
| `isRunning` | `location.type` | `3` | 13 | -0.854..+4.775 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.type` | `4` | 32 | -4.106..+0.537 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.vehicleState` | `3` | 2 | -3.065..-1.019 s | device-566d39a2c4 |
| `isRunning` | `location.vehicleState` | `4` | 38 | -0.017..+4.640 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.vehicleState` | `5` | 7 | -0.095..+0.139 s | device-566d39a2c4 |
| `isRunning` | `location.vehicleState` | `6` | 2 | +0.568..+0.939 s | device-566d39a2c4 |
