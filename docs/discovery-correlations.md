# Discovery: Zeitliche Korrelationen

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-09-08T19:16:48.432000Z`
- Analysierte Dateien: 369263
- Zeitraum: 2026-08-10T22:45:04.141000Z bis 2026-09-08T19:16:48.432000Z
- Geräte: 2
- Analyzer-Version: `0.6.2`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Zeitfenster: ±5 Sekunden. Die Treffer zeigen nur zeitliche Nähe, keine Kausalität.

| Zustand | Nahes Feld | Wert | Treffer | Abstand Min/Max | Geräte |
|---|---|---|---:|---:|---|
| `Error` | `location.type` | `1` | 4 | -4.273..-0.010 s | device-566d39a2c4 |
| `Error` | `location.vehicleState` | `5` | 3 | -4.273..-0.399 s | device-566d39a2c4 |
| `Self-Checking` | `location.mowStartType` | `0` | 1 | +0.563..+0.563 s | device-236dbf67bd |
| `Self-Checking` | `location.mowingPercentage` | `70` | 1 | +0.563..+0.563 s | device-236dbf67bd |
| `Self-Checking` | `location.type` | `1` | 5 | -0.014..+0.398 s | device-566d39a2c4 |
| `Self-Checking` | `location.type` | `2` | 1 | +0.563..+0.563 s | device-236dbf67bd |
| `Self-Checking` | `location.type` | `3` | 31 | -1.726..+2.834 s | device-566d39a2c4, device-236dbf67bd |
| `Self-Checking` | `location.type` | `4` | 22 | -0.024..+0.109 s | device-236dbf67bd |
| `Self-Checking` | `location.vehicleState` | `1` | 1 | +0.398..+0.398 s | device-566d39a2c4 |
| `Self-Checking` | `location.vehicleState` | `2` | 1 | +0.313..+0.313 s | device-566d39a2c4 |
| `Self-Checking` | `location.vehicleState` | `3` | 3 | -0.014..+0.039 s | device-566d39a2c4 |
| `inSoftwareUpdate` | `location.type` | `1` | 5 | -0.014..-0.005 s | device-566d39a2c4 |
| `inSoftwareUpdate` | `location.type` | `3` | 2 | +0.693..+2.959 s | device-566d39a2c4 |
| `inSoftwareUpdate` | `location.vehicleState` | `8` | 5 | -0.014..-0.005 s | device-566d39a2c4 |
| `isDocked` | `location.mowStartType` | `0` | 3 | +0.038..+0.572 s | device-236dbf67bd |
| `isDocked` | `location.mowStartType` | `1` | 1 | +0.052..+0.052 s | device-566d39a2c4 |
| `isDocked` | `location.mowingPercentage` | `70` | 2 | +0.038..+0.572 s | device-236dbf67bd |
| `isDocked` | `location.mowingPercentage` | `86` | 1 | +0.516..+0.516 s | device-236dbf67bd |
| `isDocked` | `location.mowingPercentage` | `94` | 1 | +0.052..+0.052 s | device-566d39a2c4 |
| `isDocked` | `location.type` | `1` | 804 | -4.993..+4.404 s | device-566d39a2c4, device-236dbf67bd |
| `isDocked` | `location.type` | `2` | 4 | +0.038..+0.572 s | device-566d39a2c4, device-236dbf67bd |
| `isDocked` | `location.type` | `3` | 34 | -0.057..+2.241 s | device-566d39a2c4, device-236dbf67bd |
| `isDocked` | `location.type` | `4` | 271 | -3.857..+4.997 s | device-566d39a2c4, device-236dbf67bd |
| `isDocked` | `location.vehicleState` | `1` | 6 | -0.104..+0.440 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `2` | 343 | -4.460..+4.404 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `3` | 164 | -3.856..+3.932 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `4` | 2 | -0.023..-0.022 s | device-566d39a2c4 |
| `isDocked` | `location.vehicleState` | `5` | 289 | -4.993..-0.007 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.mowStartType` | `0` | 83 | -4.225..+0.431 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.mowStartType` | `1` | 10 | -4.171..-0.758 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `100` | 73 | -4.225..+0.252 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.mowingPercentage` | `47` | 1 | -2.502..-2.502 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `48` | 2 | -0.758..-0.758 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `77` | 1 | -0.749..-0.749 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `89` | 1 | -0.957..-0.957 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `90` | 1 | -2.349..-2.349 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `94` | 1 | +0.431..+0.431 s | device-236dbf67bd |
| `isDocking` | `location.mowingPercentage` | `98` | 1 | -2.695..-2.695 s | device-566d39a2c4 |
| `isDocking` | `location.mowingPercentage` | `99` | 12 | -4.160..-0.965 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.type` | `1` | 714 | -4.992..+4.988 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.type` | `2` | 93 | -4.225..+0.431 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.type` | `3` | 135 | -1.936..+4.997 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.type` | `4` | 126 | -4.149..+3.388 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.vehicleState` | `3` | 1 | -4.680..-4.680 s | device-566d39a2c4 |
| `isDocking` | `location.vehicleState` | `4` | 264 | -4.992..+1.511 s | device-566d39a2c4, device-236dbf67bd |
| `isDocking` | `location.vehicleState` | `5` | 449 | -4.664..+4.988 s | device-566d39a2c4, device-236dbf67bd |
| `isIdel` | `location.type` | `1` | 302 | -4.989..+4.759 s | device-566d39a2c4 |
| `isIdel` | `location.type` | `3` | 6 | +0.505..+2.781 s | device-566d39a2c4, device-236dbf67bd |
| `isIdel` | `location.type` | `4` | 155 | -2.958..+3.099 s | device-566d39a2c4 |
| `isIdel` | `location.vehicleState` | `2` | 178 | -3.961..+1.154 s | device-566d39a2c4 |
| `isIdel` | `location.vehicleState` | `3` | 103 | -3.954..+0.158 s | device-566d39a2c4 |
| `isIdel` | `location.vehicleState` | `5` | 19 | -4.989..+4.759 s | device-566d39a2c4 |
| `isLifted` | `location.mowStartType` | `0` | 5 | -4.389..+3.958 s | device-566d39a2c4, device-236dbf67bd |
| `isLifted` | `location.mowingPercentage` | `100` | 1 | -4.389..-4.389 s | device-566d39a2c4 |
| `isLifted` | `location.mowingPercentage` | `95` | 1 | +2.974..+2.974 s | device-236dbf67bd |
| `isLifted` | `location.mowingPercentage` | `97` | 2 | -0.042..+3.958 s | device-236dbf67bd |
| `isLifted` | `location.mowingPercentage` | `99` | 1 | -0.056..-0.056 s | device-566d39a2c4 |
| `isLifted` | `location.type` | `1` | 40 | -4.439..+4.877 s | device-566d39a2c4, device-236dbf67bd |
| `isLifted` | `location.type` | `2` | 5 | -4.389..+3.958 s | device-566d39a2c4, device-236dbf67bd |
| `isLifted` | `location.type` | `3` | 1 | +2.201..+2.201 s | device-566d39a2c4 |
| `isLifted` | `location.type` | `4` | 14 | -4.014..+3.961 s | device-236dbf67bd |
| `isLifted` | `location.vehicleState` | `3` | 2 | -1.118..+4.877 s | device-566d39a2c4 |
| `isLifted` | `location.vehicleState` | `4` | 31 | -4.439..+4.850 s | device-566d39a2c4, device-236dbf67bd |
| `isMapping` | `location.type` | `1` | 15 | -0.024..+0.603 s | device-566d39a2c4 |
| `isMapping` | `location.type` | `3` | 3 | -3.212..-0.675 s | device-566d39a2c4 |
| `isMapping` | `location.type` | `4` | 3 | -3.481..+0.482 s | device-566d39a2c4 |
| `isMapping` | `location.vehicleState` | `1` | 1 | -0.021..-0.021 s | device-566d39a2c4 |
| `isMapping` | `location.vehicleState` | `2` | 1 | -0.022..-0.022 s | device-566d39a2c4 |
| `isMapping` | `location.vehicleState` | `6` | 13 | -0.024..+0.603 s | device-566d39a2c4 |
| `isPaused` | `location.mowStartType` | `1` | 2 | -1.496..-0.726 s | device-236dbf67bd |
| `isPaused` | `location.mowingPercentage` | `18` | 1 | -1.496..-1.496 s | device-236dbf67bd |
| `isPaused` | `location.mowingPercentage` | `19` | 1 | -0.726..-0.726 s | device-236dbf67bd |
| `isPaused` | `location.type` | `1` | 21 | -4.818..+3.132 s | device-566d39a2c4, device-236dbf67bd |
| `isPaused` | `location.type` | `2` | 2 | -1.496..-0.726 s | device-236dbf67bd |
| `isPaused` | `location.vehicleState` | `3` | 6 | -0.020..+3.132 s | device-566d39a2c4 |
| `isPaused` | `location.vehicleState` | `4` | 12 | -4.291..-0.267 s | device-566d39a2c4, device-236dbf67bd |
| `isPaused` | `location.vehicleState` | `5` | 3 | -4.818..-0.822 s | device-566d39a2c4 |
| `isRunning` | `location.mowStartType` | `0` | 19 | -4.746..+4.367 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.mowStartType` | `1` | 10 | -3.156..+3.947 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `100` | 9 | -4.746..+2.945 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `15` | 1 | -3.156..-3.156 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `18` | 1 | +3.947..+3.947 s | device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `19` | 1 | +1.500..+1.500 s | device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `33` | 1 | -0.083..-0.083 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `68` | 1 | +0.591..+0.591 s | device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `69` | 2 | +0.643..+0.644 s | device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `76` | 1 | +4.103..+4.103 s | device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `86` | 1 | +0.265..+0.265 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `88` | 1 | -0.004..-0.004 s | device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `89` | 1 | +0.276..+0.276 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `90` | 2 | +2.403..+4.367 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `93` | 1 | +0.129..+0.129 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `94` | 1 | +0.059..+0.059 s | device-566d39a2c4 |
| `isRunning` | `location.mowingPercentage` | `95` | 1 | +0.049..+0.049 s | device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `97` | 3 | -3.672..-0.022 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.mowingPercentage` | `99` | 1 | +1.325..+1.325 s | device-566d39a2c4 |
| `isRunning` | `location.type` | `1` | 350 | -4.756..+4.941 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.type` | `2` | 29 | -4.746..+4.367 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.type` | `3` | 35 | -3.881..+3.170 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.type` | `4` | 208 | -3.994..+3.185 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.vehicleState` | `2` | 1 | -1.356..-1.356 s | device-566d39a2c4 |
| `isRunning` | `location.vehicleState` | `4` | 345 | -4.756..+4.941 s | device-566d39a2c4, device-236dbf67bd |
| `isRunning` | `location.vehicleState` | `5` | 4 | -2.763..+0.081 s | device-566d39a2c4 |
