# Discovery: Sequenzen

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-09-08T19:16:48.432000Z`
- Analysierte Dateien: 369263
- Zeitraum: 2026-08-10T22:45:04.141000Z bis 2026-09-08T19:16:48.432000Z
- Geräte: 2
- Analyzer-Version: `0.6.2`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Übergangsmatrizen enthalten alle aufeinanderfolgenden Beobachtungen einschließlich
Wiederholungen. Sequenzen der Länge 2-4 werden pro Gerät nach dem Entfernen nur
unmittelbar gleicher Nachbarwerte gebildet. Es werden keine Zustände interpretiert.

## `state.state`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `"Error"` | `"Error"` | 5 | 0.500 | 54.207 s |
| `"Error"` | `"Self-Checking"` | 1 | 0.100 | 137.497 s |
| `"Error"` | `"isMapping"` | 4 | 0.400 | 8.129 s |
| `"Self-Checking"` | `"Self-Checking"` | 50 | 0.602 | 25.106 s |
| `"Self-Checking"` | `"isDocked"` | 31 | 0.373 | 222.735 s |
| `"Self-Checking"` | `"isIdel"` | 2 | 0.024 | 0.004 s |
| `"inSoftwareUpdate"` | `"Self-Checking"` | 1 | 0.077 | 100.367 s |
| `"inSoftwareUpdate"` | `"inSoftwareUpdate"` | 7 | 0.538 | 23.213 s |
| `"inSoftwareUpdate"` | `"isDocked"` | 5 | 0.385 | 410.397 s |
| `"isDocked"` | `"Self-Checking"` | 30 | 0.004 | 302.602 s |
| `"isDocked"` | `"inSoftwareUpdate"` | 6 | 0.001 | 1658.469 s |
| `"isDocked"` | `"isDocked"` | 7213 | 0.964 | 577.499 s |
| `"isDocked"` | `"isDocking"` | 10 | 0.001 | 0.036 s |
| `"isDocked"` | `"isIdel"` | 91 | 0.012 | 6.295 s |
| `"isDocked"` | `"isMapping"` | 6 | 0.001 | 699.318 s |
| `"isDocked"` | `"isRunning"` | 124 | 0.017 | 1170.509 s |
| `"isDocking"` | `"Error"` | 1 | 0.003 | 52.302 s |
| `"isDocking"` | `"isDocked"` | 134 | 0.368 | 37.051 s |
| `"isDocking"` | `"isDocking"` | 227 | 0.624 | 24.866 s |
| `"isDocking"` | `"isPaused"` | 1 | 0.003 | 16.379 s |
| `"isDocking"` | `"isRunning"` | 1 | 0.003 | 25.724 s |
| `"isIdel"` | `"Self-Checking"` | 1 | 0.005 | 1694.431 s |
| `"isIdel"` | `"isDocked"` | 89 | 0.420 | 1.718 s |
| `"isIdel"` | `"isDocking"` | 3 | 0.014 | 17.098 s |
| `"isIdel"` | `"isIdel"` | 104 | 0.491 | 268.891 s |
| `"isIdel"` | `"isLifted"` | 6 | 0.028 | 32.638 s |
| `"isIdel"` | `"isMapping"` | 3 | 0.014 | 11.768 s |
| `"isIdel"` | `"isPaused"` | 1 | 0.005 | 315.387 s |
| `"isIdel"` | `"isRunning"` | 5 | 0.024 | 31.999 s |
| `"isLifted"` | `"isDocked"` | 1 | 0.020 | 3220.993 s |
| `"isLifted"` | `"isIdel"` | 7 | 0.143 | 52.958 s |
| `"isLifted"` | `"isLifted"` | 34 | 0.694 | 132.039 s |
| `"isLifted"` | `"isRunning"` | 7 | 0.143 | 14.252 s |
| `"isMapping"` | `"Error"` | 4 | 0.050 | 42.719 s |
| `"isMapping"` | `"isDocked"` | 6 | 0.075 | 13.860 s |
| `"isMapping"` | `"isIdel"` | 3 | 0.037 | 30.513 s |
| `"isMapping"` | `"isMapping"` | 66 | 0.825 | 28.605 s |
| `"isMapping"` | `"isRunning"` | 1 | 0.013 | 125.258 s |
| `"isPaused"` | `"isDocking"` | 1 | 0.059 | 10.601 s |
| `"isPaused"` | `"isIdel"` | 1 | 0.059 | 11.035 s |
| `"isPaused"` | `"isLifted"` | 1 | 0.059 | 8.898 s |
| `"isPaused"` | `"isPaused"` | 9 | 0.529 | 1.078 s |
| `"isPaused"` | `"isRunning"` | 5 | 0.294 | 36.761 s |
| `"isRunning"` | `"isDocked"` | 1 | 0.000 | 0.007 s |
| `"isRunning"` | `"isDocking"` | 123 | 0.018 | 22.013 s |
| `"isRunning"` | `"isIdel"` | 4 | 0.001 | 30.042 s |
| `"isRunning"` | `"isLifted"` | 8 | 0.001 | 32.430 s |
| `"isRunning"` | `"isMapping"` | 1 | 0.000 | 7.978 s |
| `"isRunning"` | `"isPaused"` | 6 | 0.001 | 18.747 s |
| `"isRunning"` | `"isRunning"` | 6527 | 0.979 | 89.100 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `"isDocking" → "isDocked"` | 134 |
| `"isDocked" → "isRunning"` | 124 |
| `"isRunning" → "isDocking"` | 123 |
| `"isDocked" → "isIdel"` | 91 |
| `"isIdel" → "isDocked"` | 89 |
| `"Self-Checking" → "isDocked"` | 31 |
| `"isDocked" → "Self-Checking"` | 30 |
| `"isDocked" → "isDocking"` | 10 |
| `"isRunning" → "isLifted"` | 8 |
| `"isLifted" → "isIdel"` | 7 |
| `"isLifted" → "isRunning"` | 7 |
| `"isDocked" → "inSoftwareUpdate"` | 6 |
| `"isDocked" → "isMapping"` | 6 |
| `"isIdel" → "isLifted"` | 6 |
| `"isMapping" → "isDocked"` | 6 |
| `"isRunning" → "isPaused"` | 6 |
| `"inSoftwareUpdate" → "isDocked"` | 5 |
| `"isIdel" → "isRunning"` | 5 |
| `"isPaused" → "isRunning"` | 5 |
| `"Error" → "isMapping"` | 4 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `"isRunning" → "isDocking" → "isDocked"` | 121 |
| `"isDocked" → "isRunning" → "isDocking"` | 114 |
| `"isDocked" → "isIdel" → "isDocked"` | 89 |
| `"isDocking" → "isDocked" → "isIdel"` | 80 |
| `"isIdel" → "isDocked" → "isRunning"` | 74 |
| `"isDocked" → "Self-Checking" → "isDocked"` | 30 |
| `"Self-Checking" → "isDocked" → "isRunning"` | 22 |
| `"isDocking" → "isDocked" → "Self-Checking"` | 22 |
| `"isDocking" → "isDocked" → "isRunning"` | 19 |
| `"isDocked" → "isDocking" → "isDocked"` | 10 |
| `"isDocking" → "isDocked" → "isDocking"` | 10 |
| `"isIdel" → "isDocked" → "isIdel"` | 10 |
| `"Self-Checking" → "isDocked" → "Self-Checking"` | 8 |
| `"isRunning" → "isLifted" → "isRunning"` | 7 |
| `"isDocked" → "inSoftwareUpdate" → "isDocked"` | 5 |
| `"isDocked" → "isRunning" → "isLifted"` | 5 |
| `"isIdel" → "isLifted" → "isIdel"` | 5 |
| `"isLifted" → "isIdel" → "isLifted"` | 5 |
| `"isDocked" → "isMapping" → "isDocked"` | 4 |
| `"isIdel" → "isDocked" → "isMapping"` | 4 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `"isDocked" → "isRunning" → "isDocking" → "isDocked"` | 112 |
| `"isRunning" → "isDocking" → "isDocked" → "isIdel"` | 80 |
| `"isDocking" → "isDocked" → "isIdel" → "isDocked"` | 79 |
| `"isDocked" → "isIdel" → "isDocked" → "isRunning"` | 74 |
| `"isIdel" → "isDocked" → "isRunning" → "isDocking"` | 69 |
| `"isDocking" → "isDocked" → "Self-Checking" → "isDocked"` | 22 |
| `"isDocked" → "Self-Checking" → "isDocked" → "isRunning"` | 21 |
| `"Self-Checking" → "isDocked" → "isRunning" → "isDocking"` | 20 |
| `"isDocking" → "isDocked" → "isRunning" → "isDocking"` | 17 |
| `"isRunning" → "isDocking" → "isDocked" → "isRunning"` | 17 |
| `"isRunning" → "isDocking" → "isDocked" → "Self-Checking"` | 13 |
| `"isDocked" → "isIdel" → "isDocked" → "isIdel"` | 10 |
| `"isDocking" → "isDocked" → "isDocking" → "isDocked"` | 10 |
| `"isIdel" → "isDocked" → "isIdel" → "isDocked"` | 10 |
| `"isDocked" → "isDocking" → "isDocked" → "Self-Checking"` | 9 |
| `"isRunning" → "isDocking" → "isDocked" → "isDocking"` | 9 |
| `"Self-Checking" → "isDocked" → "Self-Checking" → "isDocked"` | 8 |
| `"isDocked" → "Self-Checking" → "isDocked" → "Self-Checking"` | 8 |
| `"isDocked" → "isIdel" → "isDocked" → "isMapping"` | 4 |
| `"isDocked" → "isRunning" → "isLifted" → "isRunning"` | 4 |

## `location.vehicleState`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `1` | `1` | 10894 | 0.991 | 359.671 s |
| `1` | `2` | 16 | 0.001 | 120.750 s |
| `1` | `3` | 1 | 0.000 | 2458.502 s |
| `1` | `4` | 73 | 0.007 | 588.989 s |
| `1` | `5` | 1 | 0.000 | 204.007 s |
| `1` | `6` | 4 | 0.000 | 91.177 s |
| `1` | `8` | 5 | 0.000 | 171.519 s |
| `2` | `1` | 95 | 0.067 | 267.047 s |
| `2` | `2` | 1189 | 0.841 | 290.650 s |
| `2` | `3` | 79 | 0.056 | 2.916 s |
| `2` | `4` | 50 | 0.035 | 145.917 s |
| `2` | `6` | 1 | 0.001 | 127.700 s |
| `3` | `2` | 81 | 0.491 | 42.117 s |
| `3` | `3` | 75 | 0.455 | 316.593 s |
| `3` | `4` | 4 | 0.024 | 911.781 s |
| `3` | `5` | 4 | 0.024 | 8.620 s |
| `3` | `6` | 1 | 0.006 | 38.648 s |
| `4` | `3` | 4 | 0.000 | 979.524 s |
| `4` | `4` | 290978 | 1.000 | 2.008 s |
| `4` | `5` | 125 | 0.000 | 3.120 s |
| `5` | `1` | 1 | 0.000 | 120.932 s |
| `5` | `2` | 123 | 0.025 | 52.386 s |
| `5` | `3` | 4 | 0.001 | 192.669 s |
| `5` | `4` | 2 | 0.000 | 1.685 s |
| `5` | `5` | 4853 | 0.974 | 2.036 s |
| `5` | `6` | 2 | 0.000 | 13.691 s |
| `6` | `1` | 1 | 0.025 | 7.999 s |
| `6` | `2` | 4 | 0.100 | 24.483 s |
| `6` | `3` | 1 | 0.025 | 7.931 s |
| `6` | `5` | 2 | 0.050 | 11.023 s |
| `6` | `6` | 32 | 0.800 | 29.495 s |
| `8` | `1` | 3 | 0.600 | 739.036 s |
| `8` | `2` | 1 | 0.200 | 397.358 s |
| `8` | `3` | 1 | 0.200 | 150.253 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `4 → 5` | 125 |
| `5 → 2` | 123 |
| `2 → 1` | 95 |
| `3 → 2` | 81 |
| `2 → 3` | 79 |
| `1 → 4` | 73 |
| `2 → 4` | 50 |
| `1 → 2` | 16 |
| `1 → 8` | 5 |
| `1 → 6` | 4 |
| `3 → 4` | 4 |
| `3 → 5` | 4 |
| `4 → 3` | 4 |
| `5 → 3` | 4 |
| `6 → 2` | 4 |
| `8 → 1` | 3 |
| `5 → 4` | 2 |
| `5 → 6` | 2 |
| `6 → 5` | 2 |
| `1 → 3` | 1 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `4 → 5 → 2` | 121 |
| `2 → 3 → 2` | 79 |
| `5 → 2 → 3` | 79 |
| `1 → 4 → 5` | 73 |
| `2 → 1 → 4` | 70 |
| `2 → 4 → 5` | 46 |
| `3 → 2 → 4` | 44 |
| `5 → 2 → 1` | 40 |
| `3 → 2 → 1` | 36 |
| `1 → 2 → 1` | 14 |
| `2 → 1 → 2` | 14 |
| `2 → 1 → 6` | 4 |
| `2 → 4 → 3` | 4 |
| `3 → 4 → 5` | 4 |
| `5 → 2 → 4` | 4 |
| `6 → 2 → 1` | 4 |
| `1 → 6 → 2` | 3 |
| `1 → 8 → 1` | 3 |
| `2 → 1 → 8` | 3 |
| `4 → 3 → 4` | 3 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `4 → 5 → 2 → 3` | 79 |
| `5 → 2 → 3 → 2` | 79 |
| `2 → 1 → 4 → 5` | 70 |
| `1 → 4 → 5 → 2` | 69 |
| `2 → 4 → 5 → 2` | 46 |
| `2 → 3 → 2 → 4` | 44 |
| `3 → 2 → 4 → 5` | 40 |
| `4 → 5 → 2 → 1` | 38 |
| `5 → 2 → 1 → 4` | 36 |
| `2 → 3 → 2 → 1` | 34 |
| `3 → 2 → 1 → 4` | 19 |
| `2 → 1 → 2 → 1` | 13 |
| `1 → 2 → 1 → 4` | 12 |
| `3 → 2 → 1 → 2` | 12 |
| `3 → 2 → 4 → 3` | 4 |
| `3 → 4 → 5 → 2` | 4 |
| `4 → 5 → 2 → 4` | 4 |
| `5 → 2 → 4 → 5` | 4 |
| `1 → 6 → 2 → 1` | 3 |
| `2 → 1 → 6 → 2` | 3 |

## `location.type`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `1` | `1` | 270815 | 0.877 | 7.125 s |
| `1` | `2` | 25533 | 0.083 | 1.504 s |
| `1` | `3` | 8236 | 0.027 | 4.011 s |
| `1` | `4` | 4121 | 0.013 | 51.738 s |
| `2` | `1` | 25566 | 0.985 | 0.782 s |
| `2` | `2` | 215 | 0.008 | 0.194 s |
| `2` | `3` | 105 | 0.004 | 6.931 s |
| `2` | `4` | 74 | 0.003 | 4.552 s |
| `3` | `1` | 8270 | 0.788 | 237.410 s |
| `3` | `2` | 154 | 0.015 | 6.087 s |
| `3` | `3` | 185 | 0.018 | 229.737 s |
| `3` | `4` | 1892 | 0.180 | 96.776 s |
| `4` | `1` | 4054 | 0.445 | 44.954 s |
| `4` | `2` | 58 | 0.006 | 7.023 s |
| `4` | `3` | 1975 | 0.217 | 4.429 s |
| `4` | `4` | 3032 | 0.332 | 121.895 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `2 → 1` | 25566 |
| `1 → 2` | 25533 |
| `3 → 1` | 8270 |
| `1 → 3` | 8236 |
| `1 → 4` | 4121 |
| `4 → 1` | 4054 |
| `4 → 3` | 1975 |
| `3 → 4` | 1892 |
| `3 → 2` | 154 |
| `2 → 3` | 105 |
| `2 → 4` | 74 |
| `4 → 2` | 58 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `1 → 2 → 1` | 25379 |
| `2 → 1 → 2` | 22415 |
| `1 → 3 → 1` | 7110 |
| `3 → 1 → 3` | 5452 |
| `1 → 4 → 1` | 2230 |
| `1 → 4 → 3` | 1840 |
| `3 → 4 → 1` | 1772 |
| `2 → 1 → 3` | 1662 |
| `3 → 1 → 2` | 1658 |
| `2 → 1 → 4` | 1489 |
| `4 → 1 → 4` | 1474 |
| `4 → 1 → 2` | 1460 |
| `3 → 1 → 4` | 1158 |
| `4 → 1 → 3` | 1120 |
| `4 → 3 → 1` | 1065 |
| `1 → 3 → 4` | 991 |
| `4 → 3 → 4` | 892 |
| `3 → 2 → 1` | 141 |
| `1 → 3 → 2` | 135 |
| `3 → 4 → 3` | 113 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `2 → 1 → 2 → 1` | 22278 |
| `1 → 2 → 1 → 2` | 22267 |
| `1 → 3 → 1 → 3` | 5307 |
| `3 → 1 → 3 → 1` | 5241 |
| `3 → 1 → 2 → 1` | 1650 |
| `1 → 2 → 1 → 3` | 1637 |
| `1 → 3 → 1 → 2` | 1557 |
| `2 → 1 → 3 → 1` | 1541 |
| `1 → 2 → 1 → 4` | 1475 |
| `4 → 1 → 2 → 1` | 1451 |
| `2 → 1 → 4 → 1` | 1430 |
| `1 → 4 → 1 → 2` | 1403 |
| `3 → 4 → 1 → 4` | 1315 |
| `4 → 1 → 4 → 3` | 1292 |
| `1 → 4 → 3 → 1` | 1003 |
| `1 → 3 → 4 → 1` | 925 |
| `4 → 3 → 1 → 4` | 905 |
| `4 → 3 → 4 → 1` | 840 |
| `1 → 4 → 3 → 4` | 824 |
| `4 → 1 → 3 → 4` | 770 |

## `location.action`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `-1` | `-1` | 4110 | 0.424 | 634.623 s |
| `-1` | `5` | 5260 | 0.543 | 58.376 s |
| `-1` | `8` | 312 | 0.032 | 449.000 s |
| `5` | `-1` | 5328 | 0.459 | 199.661 s |
| `5` | `5` | 6189 | 0.533 | 68.943 s |
| `5` | `8` | 87 | 0.007 | 807.429 s |
| `8` | `-1` | 244 | 0.052 | 337.980 s |
| `8` | `5` | 155 | 0.033 | 343.007 s |
| `8` | `8` | 4273 | 0.915 | 25.887 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `5 → -1` | 5328 |
| `-1 → 5` | 5260 |
| `-1 → 8` | 312 |
| `8 → -1` | 244 |
| `8 → 5` | 155 |
| `5 → 8` | 87 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `-1 → 5 → -1` | 5188 |
| `5 → -1 → 5` | 5029 |
| `5 → -1 → 8` | 297 |
| `8 → -1 → 5` | 231 |
| `-1 → 8 → -1` | 182 |
| `8 → 5 → -1` | 140 |
| `-1 → 8 → 5` | 130 |
| `-1 → 5 → 8` | 72 |
| `5 → 8 → -1` | 62 |
| `5 → 8 → 5` | 25 |
| `8 → 5 → 8` | 15 |
| `8 → -1 → 8` | 13 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `5 → -1 → 5 → -1` | 4961 |
| `-1 → 5 → -1 → 5` | 4890 |
| `-1 → 5 → -1 → 8` | 296 |
| `8 → -1 → 5 → -1` | 227 |
| `5 → -1 → 8 → -1` | 174 |
| `-1 → 8 → -1 → 5` | 173 |
| `8 → 5 → -1 → 5` | 139 |
| `5 → -1 → 8 → 5` | 123 |
| `-1 → 8 → 5 → -1` | 119 |
| `5 → -1 → 5 → 8` | 68 |
| `5 → 8 → -1 → 5` | 58 |
| `-1 → 5 → 8 → -1` | 50 |
| `-1 → 5 → 8 → 5` | 22 |
| `5 → 8 → 5 → -1` | 21 |
| `8 → 5 → 8 → -1` | 12 |
| `-1 → 8 → 5 → 8` | 11 |
| `-1 → 8 → -1 → 8` | 9 |
| `8 → -1 → 8 → -1` | 8 |
| `8 → -1 → 8 → 5` | 5 |
| `5 → 8 → -1 → 8` | 4 |

## `location.subAction`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `6` | `6` | 4670 | 1.000 | 1039.857 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| — | 0 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| — | 0 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| — | 0 |

## `location.currentMowBoundary`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `0` | `0` | 5 | 0.091 | 4560.957 s |
| `0` | `1` | 20 | 0.364 | 1418.919 s |
| `0` | `12` | 5 | 0.091 | 6795.278 s |
| `0` | `14` | 7 | 0.127 | 10453.730 s |
| `0` | `17` | 2 | 0.036 | 113.761 s |
| `0` | `2` | 2 | 0.036 | 50.558 s |
| `0` | `24` | 4 | 0.073 | 131.451 s |
| `0` | `26` | 1 | 0.018 | 125.044 s |
| `0` | `28` | 3 | 0.055 | 4543.141 s |
| `0` | `58` | 6 | 0.109 | 104.536 s |
| `1` | `0` | 9 | 0.003 | 70655.527 s |
| `1` | `1` | 2602 | 0.989 | 20.343 s |
| `1` | `58` | 20 | 0.008 | 514.550 s |
| `12` | `0` | 2 | 0.002 | 5342.102 s |
| `12` | `12` | 890 | 0.987 | 44.992 s |
| `12` | `14` | 3 | 0.003 | 29014.646 s |
| `12` | `17` | 1 | 0.001 | 1.880 s |
| `12` | `18` | 3 | 0.003 | 12365.302 s |
| `12` | `27` | 2 | 0.002 | 57.086 s |
| `12` | `28` | 1 | 0.001 | 55.064 s |
| `13` | `0` | 19 | 0.007 | 78970.236 s |
| `13` | `1` | 9 | 0.003 | 49.654 s |
| `13` | `13` | 2569 | 0.989 | 17.136 s |
| `14` | `12` | 2 | 0.000 | 236.177 s |
| `14` | `13` | 29 | 0.006 | 50.140 s |
| `14` | `14` | 5044 | 0.985 | 22.904 s |
| `14` | `17` | 2 | 0.000 | 105.076 s |
| `14` | `18` | 13 | 0.003 | 121.430 s |
| `14` | `2` | 25 | 0.005 | 57.762 s |
| `14` | `27` | 1 | 0.000 | 6730.179 s |
| `14` | `28` | 5 | 0.001 | 21.781 s |
| `17` | `14` | 21 | 0.010 | 27.287 s |
| `17` | `17` | 2166 | 0.988 | 19.809 s |
| `17` | `18` | 3 | 0.001 | 36.361 s |
| `17` | `27` | 1 | 0.000 | 7.436 s |
| `17` | `28` | 1 | 0.000 | 409.930 s |
| `18` | `0` | 4 | 0.002 | 5491.732 s |
| `18` | `14` | 2 | 0.001 | 61459.729 s |
| `18` | `17` | 13 | 0.008 | 20.546 s |
| `18` | `18` | 1623 | 0.984 | 13.867 s |
| `18` | `2` | 4 | 0.002 | 20.688 s |
| `18` | `26` | 1 | 0.001 | 4281.193 s |
| `18` | `28` | 2 | 0.001 | 5.491 s |
| `2` | `0` | 7 | 0.003 | 20967.533 s |
| `2` | `12` | 2 | 0.001 | 2.600 s |
| `2` | `14` | 3 | 0.001 | 804.750 s |
| `2` | `18` | 2 | 0.001 | 381.894 s |
| `2` | `2` | 2632 | 0.987 | 96.096 s |
| `2` | `27` | 3 | 0.001 | 21888.248 s |
| `2` | `28` | 17 | 0.006 | 67.629 s |
| `24` | `14` | 29 | 0.015 | 143.044 s |
| `24` | `24` | 1946 | 0.985 | 11.876 s |
| `26` | `0` | 1 | 0.001 | 19904.199 s |
| `26` | `12` | 2 | 0.001 | 2.001 s |
| `26` | `14` | 5 | 0.003 | 64190.209 s |
| `26` | `17` | 6 | 0.004 | 33303.990 s |
| `26` | `18` | 4 | 0.003 | 16299.620 s |
| `26` | `2` | 3 | 0.002 | 387.787 s |
| `26` | `26` | 1446 | 0.981 | 18.025 s |
| `26` | `27` | 2 | 0.001 | 8.903 s |
| `26` | `28` | 5 | 0.003 | 19155.277 s |
| `27` | `0` | 1 | 0.004 | 1.038 s |
| `27` | `12` | 1 | 0.004 | 41538.485 s |
| `27` | `14` | 4 | 0.016 | 30719.132 s |
| `27` | `17` | 2 | 0.008 | 3594.890 s |
| `27` | `18` | 1 | 0.004 | 2.959 s |
| `27` | `27` | 236 | 0.963 | 12.037 s |
| `28` | `0` | 5 | 0.002 | 14001.484 s |
| `28` | `14` | 2 | 0.001 | 71757.693 s |
| `28` | `26` | 26 | 0.010 | 240.636 s |
| `28` | `28` | 2679 | 0.988 | 93.184 s |
| `58` | `0` | 1 | 0.001 | 29221.040 s |
| `58` | `24` | 25 | 0.014 | 41.958 s |
| `58` | `58` | 1713 | 0.985 | 15.309 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `14 → 13` | 29 |
| `24 → 14` | 29 |
| `28 → 26` | 26 |
| `14 → 2` | 25 |
| `58 → 24` | 25 |
| `17 → 14` | 21 |
| `0 → 1` | 20 |
| `1 → 58` | 20 |
| `13 → 0` | 19 |
| `2 → 28` | 17 |
| `14 → 18` | 13 |
| `18 → 17` | 13 |
| `1 → 0` | 9 |
| `13 → 1` | 9 |
| `0 → 14` | 7 |
| `2 → 0` | 7 |
| `0 → 58` | 6 |
| `26 → 17` | 6 |
| `0 → 12` | 5 |
| `14 → 28` | 5 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `24 → 14 → 13` | 29 |
| `58 → 24 → 14` | 25 |
| `0 → 1 → 58` | 20 |
| `1 → 58 → 24` | 20 |
| `17 → 14 → 2` | 20 |
| `13 → 0 → 1` | 19 |
| `14 → 13 → 0` | 19 |
| `2 → 28 → 26` | 16 |
| `14 → 2 → 28` | 15 |
| `18 → 17 → 14` | 13 |
| `14 → 18 → 17` | 11 |
| `13 → 1 → 0` | 9 |
| `14 → 13 → 1` | 9 |
| `28 → 26 → 17` | 6 |
| `0 → 14 → 18` | 5 |
| `0 → 58 → 24` | 5 |
| `1 → 0 → 58` | 5 |
| `14 → 28 → 26` | 5 |
| `26 → 14 → 18` | 5 |
| `28 → 26 → 28` | 5 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `58 → 24 → 14 → 13` | 25 |
| `0 → 1 → 58 → 24` | 20 |
| `1 → 58 → 24 → 14` | 20 |
| `13 → 0 → 1 → 58` | 19 |
| `14 → 13 → 0 → 1` | 19 |
| `24 → 14 → 13 → 0` | 19 |
| `14 → 2 → 28 → 26` | 14 |
| `17 → 14 → 2 → 28` | 13 |
| `18 → 17 → 14 → 2` | 13 |
| `14 → 18 → 17 → 14` | 11 |
| `14 → 13 → 1 → 0` | 9 |
| `24 → 14 → 13 → 1` | 9 |
| `0 → 58 → 24 → 14` | 5 |
| `13 → 1 → 0 → 58` | 5 |
| `2 → 28 → 26 → 28` | 5 |
| `26 → 14 → 18 → 17` | 5 |
| `0 → 14 → 18 → 17` | 4 |
| `0 → 24 → 14 → 13` | 4 |
| `1 → 0 → 58 → 24` | 4 |
| `28 → 26 → 28 → 0` | 4 |

## `location.partitionIds`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `[1,13,14,24,58]` | `[1,13,14,24,58]` | 311 | 1.000 | 5863.919 s |
| `[1,13,14,24]` | `[1,13,14,24,58]` | 1 | 0.013 | 167157.485 s |
| `[1,13,14,24]` | `[1,13,14,24]` | 78 | 0.975 | 3470.198 s |
| `[1,13,14,24]` | `[58]` | 1 | 0.013 | 28565.761 s |
| `[12]` | `[12]` | 70 | 0.946 | 300.215 s |
| `[12]` | `[2,14,17,18,26,28]` | 4 | 0.054 | 36897.192 s |
| `[2,14,17,18,26,27,28]` | `[12]` | 1 | 0.004 | 12661.107 s |
| `[2,14,17,18,26,27,28]` | `[2,14,17,18,26,27,28]` | 245 | 0.992 | 321.305 s |
| `[2,14,17,18,26,27,28]` | `[2,14,17,18,26,28]` | 1 | 0.004 | 50809.788 s |
| `[2,14,17,18,26,28]` | `[12]` | 3 | 0.002 | 22773.456 s |
| `[2,14,17,18,26,28]` | `[2,14,17,18,26,27,28]` | 1 | 0.001 | 64513.224 s |
| `[2,14,17,18,26,28]` | `[2,14,17,18,26,28]` | 1248 | 0.997 | 1170.900 s |
| `[2,14,18,26,27]` | `[2,14,18,26,27]` | 25 | 0.962 | 329.386 s |
| `[2,14,18,26,27]` | `[2]` | 1 | 0.038 | 210.478 s |
| `[2,18,26,28]` | `[2,14,18,26,27]` | 1 | 0.045 | 70614.392 s |
| `[2,18,26,28]` | `[2,18,26,28]` | 21 | 0.955 | 312.065 s |
| `[2]` | `[2,14,17,18,26,27,28]` | 1 | 0.250 | 238209.449 s |
| `[2]` | `[2]` | 3 | 0.750 | 251.215 s |
| `[58]` | `[1,13,14,24]` | 1 | 1.000 | 138394.828 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `[12] → [2,14,17,18,26,28]` | 4 |
| `[2,14,17,18,26,28] → [12]` | 3 |
| `[1,13,14,24] → [1,13,14,24,58]` | 1 |
| `[1,13,14,24] → [58]` | 1 |
| `[2,14,17,18,26,27,28] → [12]` | 1 |
| `[2,14,17,18,26,27,28] → [2,14,17,18,26,28]` | 1 |
| `[2,14,17,18,26,28] → [2,14,17,18,26,27,28]` | 1 |
| `[2,14,18,26,27] → [2]` | 1 |
| `[2,18,26,28] → [2,14,18,26,27]` | 1 |
| `[2] → [2,14,17,18,26,27,28]` | 1 |
| `[58] → [1,13,14,24]` | 1 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `[2,14,17,18,26,28] → [12] → [2,14,17,18,26,28]` | 3 |
| `[12] → [2,14,17,18,26,28] → [12]` | 2 |
| `[1,13,14,24] → [58] → [1,13,14,24]` | 1 |
| `[12] → [2,14,17,18,26,28] → [2,14,17,18,26,27,28]` | 1 |
| `[2,14,17,18,26,27,28] → [12] → [2,14,17,18,26,28]` | 1 |
| `[2,14,17,18,26,27,28] → [2,14,17,18,26,28] → [12]` | 1 |
| `[2,14,17,18,26,28] → [2,14,17,18,26,27,28] → [2,14,17,18,26,28]` | 1 |
| `[2,14,18,26,27] → [2] → [2,14,17,18,26,27,28]` | 1 |
| `[2,18,26,28] → [2,14,18,26,27] → [2]` | 1 |
| `[2] → [2,14,17,18,26,27,28] → [12]` | 1 |
| `[58] → [1,13,14,24] → [1,13,14,24,58]` | 1 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `[12] → [2,14,17,18,26,28] → [12] → [2,14,17,18,26,28]` | 2 |
| `[2,14,17,18,26,28] → [12] → [2,14,17,18,26,28] → [12]` | 2 |
| `[1,13,14,24] → [58] → [1,13,14,24] → [1,13,14,24,58]` | 1 |
| `[12] → [2,14,17,18,26,28] → [2,14,17,18,26,27,28] → [2,14,17,18,26,28]` | 1 |
| `[2,14,17,18,26,27,28] → [12] → [2,14,17,18,26,28] → [2,14,17,18,26,27,28]` | 1 |
| `[2,14,17,18,26,27,28] → [2,14,17,18,26,28] → [12] → [2,14,17,18,26,28]` | 1 |
| `[2,14,17,18,26,28] → [2,14,17,18,26,27,28] → [2,14,17,18,26,28] → [12]` | 1 |
| `[2,14,18,26,27] → [2] → [2,14,17,18,26,27,28] → [12]` | 1 |
| `[2,18,26,28] → [2,14,18,26,27] → [2] → [2,14,17,18,26,27,28]` | 1 |
| `[2] → [2,14,17,18,26,27,28] → [12] → [2,14,17,18,26,28]` | 1 |

## Gleichzeitige Änderungen bei Boundarywechseln

Fenster: ±3 Sekunden; die Tabelle zeigt zeitliche Nähe, keine Ursache.

| Zeitpunkt | Boundary | Weitere beobachtete Wechsel |
|---|---|---|
| 2026-08-11T05:02:15.592000Z | `14`→`17` | `location.action` -1→8; `location.currentMowProgress` 10000→231; `location.subtotalArea` "479.63"→"480.22"; `location.type` 1→2; `location.type` 1→4; `location.type` 2→1 |
| 2026-08-11T05:25:31.497000Z | `17`→`14` | `location.currentMowProgress` 9920→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "530.5"→"441.27"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T06:07:48.547000Z | `14`→`2` | `location.currentMowProgress` 9905→0; `location.subtotalArea` "530.16"→"430.28"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T08:18:38.170000Z | `2`→`12` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "531.1"→"432.04"; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-11T09:15:04.865000Z | `12`→`18` | `location.action` -1→5; `location.currentMowProgress` 9911→0; `location.subtotalArea` "531.44"→"502.52"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T09:34:44.731000Z | `18`→`28` | `location.currentMowProgress` 10000→2; `location.currentMowProgress` 9923→10000; `location.subtotalArea` "531.83"→"532.05"; `location.subtotalArea` "532.05"→"394.43"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-11T12:03:33.776000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 9904→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "531.5"→"516.92"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T12:14:40.534000Z | `26`→`27` | `location.action` 5→-1; `location.currentMowProgress` 9917→0; `location.subtotalArea` "532.54"→"526.17"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T05:00:50.620000Z | `27`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→90; `location.subtotalArea` "532.34"→"480.51"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-12T05:02:40.720000Z | `14`→`17` | `location.action` -1→8; `location.currentMowProgress` 10000→239; `location.subtotalArea` "480.51"→"481.72"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T05:31:10.717000Z | `17`→`14` | `location.currentMowProgress` 9909→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "532.03"→"442.73"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T06:10:14.534000Z | `14`→`2` | `location.currentMowProgress` 9905→0; `location.subtotalArea` "531.9"→"431.95"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T08:11:52.106000Z | `2`→`12` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9905→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "531.67"→"532.52"; `location.subtotalArea` "532.52"→"432.39"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-12T09:12:52.987000Z | `12`→`18` | `location.currentMowProgress` 9922→0; `location.subtotalArea` "532.68"→"503.91"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T09:31:58.035000Z | `18`→`28` | `location.currentMowProgress` 10000→0; `location.subtotalArea` "533.64"→"395.3"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1; `location.type` 3→1 |
| 2026-08-12T11:56:58.002000Z | `28`→`26` | `location.currentMowProgress` 9907→11; `location.mowingPercentage` 99→100; `location.subtotalArea` "532.95"→"518.25"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T12:08:23.876000Z | `26`→`27` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9911→10000; `location.subtotalArea` "533.78"→"533.89"; `location.subtotalArea` "533.89"→"527.72"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-13T05:40:41.613000Z | `27`→`14` | `location.action` 5→-1; `location.currentMowProgress` 10000→2709; `location.subtotalArea` "534.43"→"468.64"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T06:14:03.471000Z | `14`→`2` | `location.currentMowProgress` 9902→0; `location.subtotalArea` "533.33"→"433.62"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1; `location.type` 3→1 |
| 2026-08-13T08:02:46.840000Z | `2`→`0` | `location.currentMowProgress` 7905→0; `location.mowingPercentage` 100→96; `location.subtotalArea` "512.68"→"0.0"; `location.type` 2→4; `location.type` 3→2; `location.type` 4→3 |
| 2026-08-13T10:50:01.370000Z | `0`→`14` | `location.currentMowProgress` 0→10000; `location.mowingPercentage` 96→93; `location.type` 1→4; `location.type` 3→1; `location.type` 3→4; `location.type` 4→2; `location.type` 4→3; `location.vehicleState` 1→4 |
| 2026-08-13T10:50:57.998000Z | `14`→`2` | `location.action` -1→5; `location.currentMowProgress` 10000→7922; `location.mowingPercentage` 93→27; `location.subtotalArea` "0.0"→"79.76"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T11:06:47.971000Z | `2`→`28` | `location.action` -1→8; `location.currentMowProgress` 10000→145; `location.subtotalArea` "101.11"→"103.16"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T12:11:17.957000Z | `28`→`26` | `location.currentMowProgress` 9900→0; `location.mowingPercentage` 83→84; `location.subtotalArea` "238.62"→"239.84"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T12:22:14.995000Z | `26`→`18` | `location.currentMowProgress` 9733→0; `location.subtotalArea` "255.16"→"255.47"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T05:00:38.042000Z | `18`→`14` | `location.action` 5→-1; `location.mowingPercentage` 99→81; `location.subtotalArea` "285.04"→"433.55"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-14T05:01:58.106000Z | `14`→`12` | `location.action` -1→8; `location.currentMowProgress` 10000→135; `location.subtotalArea` "433.55"→"434.91"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T06:05:37.300000Z | `12`→`27` | `location.currentMowProgress` 9908→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "534.46"→"528.7"; `location.type` 1→3; `location.type` 2→1; `location.type` 3→2 |
| 2026-08-14T06:11:26.996000Z | `27`→`17` | `location.action` 5→-1; `location.currentMowProgress` 9533→0; `location.subtotalArea` "535.13"→"483.54"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T06:43:26.035000Z | `17`→`14` | `location.currentMowProgress` 9909→0; `location.subtotalArea` "534.93"→"445.49"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T07:05:16.153000Z | `14`→`12` | `location.currentMowProgress` 4106→0; `location.mowingPercentage` 100→81; `location.subtotalArea` "482.45"→"433.55"; `location.type` 1→2 |
| 2026-08-14T08:13:21.235000Z | `12`→`14` | `location.currentMowProgress` 0→4159; `location.mowingPercentage` 81→100; `location.subtotalArea` "433.55"→"482.93"; `location.type` 1→2; `location.type` 1→4; `location.type` 2→4; `location.type` 4→1; `location.type` 4→3; `location.vehicleState` 2→4 |
| 2026-08-14T08:45:01.905000Z | `14`→`18` | `location.currentMowProgress` 9900→10; `location.mowingPercentage` 36→37; `location.subtotalArea` "89.22"→"90.12"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T09:03:28.882000Z | `18`→`2` | `location.currentMowProgress` 9967→3; `location.subtotalArea` "119.61"→"119.74"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T10:33:56.907000Z | `2`→`14` | `location.currentMowProgress` 8107→0; `location.mowingPercentage` 82→33; `location.subtotalArea` "201.72"→"82.03"; `location.type` 1→4; `location.type` 2→1; `location.type` 3→4; `location.type` 4→1; `location.type` 4→2; `location.vehicleState` 2→4 |
| 2026-08-14T10:38:25.746000Z | `14`→`2` | `location.currentMowProgress` 0→8216; `location.mowingPercentage` 33→82; `location.subtotalArea` "82.03"→"83.13"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T05:01:28.355000Z | `2`→`27` | `location.action` 5→8; `location.currentMowProgress` 10000→253; `location.mowingPercentage` 99→73; `location.subtotalArea` "101.0"→"393.83"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T05:06:18.193000Z | `27`→`14` | `location.currentMowProgress` 9893→24; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T05:53:57.188000Z | `14`→`28` | `location.currentMowProgress` 10000→0; `location.subtotalArea` "489.81"→"351.09"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T08:16:36.873000Z | `28`→`26` | `location.currentMowProgress` 9808→0; `location.subtotalArea` "486.26"→"487.22"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T08:26:13.909000Z | `26`→`12` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9914→10000; `location.subtotalArea` "502.82"→"502.95"; `location.subtotalArea` "502.95"→"401.09"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-15T10:25:34.852000Z | `12`→`0` | `location.currentMowProgress` 9922→0; `location.subtotalArea` "499.12"→"447.67"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T10:28:34.597000Z | `0`→`17` | `location.action` 5→8; `location.currentMowProgress` 0→145; `location.subtotalArea` "447.67"→"448.41"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T10:56:04.497000Z | `17`→`18` | `location.currentMowProgress` 9919→0; `location.subtotalArea` "498.97"→"499.38"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T11:14:01.459000Z | `18`→`2` | `location.action` 5→-1; `location.currentMowProgress` 9908→0; `location.subtotalArea` "528.78"→"428.04"; `location.type` 1→4; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-16T05:39:59.451000Z | `2`→`27` | `location.action` 5→-1; `location.currentMowProgress` 9902→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "529.01"→"523.39"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-16T05:45:47.532000Z | `27`→`0` | `location.action` -1→5; `location.currentMowProgress` 9827→9909; `location.currentMowProgress` 9909→0; `location.subtotalArea` "529.94"→"529.99"; `location.subtotalArea` "529.99"→"440.29"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-16T05:47:16.452000Z | `0`→`14` | `location.action` 5→8; `location.currentMowProgress` 0→171; `location.subtotalArea` "440.29"→"441.82"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-16T06:30:39.520000Z | `14`→`28` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9900→10000; `location.subtotalArea` "529.18"→"530.06"; `location.subtotalArea` "530.06"→"393.93"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-16T08:54:19.730000Z | `28`→`26` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9908→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "531.33"→"532.71"; `location.subtotalArea` "532.71"→"516.97"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-16T09:06:18.729000Z | `26`→`12` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9927→10000; `location.subtotalArea` "532.98"→"533.08"; `location.subtotalArea` "533.08"→"434.65"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-16T11:27:43.508000Z | `12`→`17` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→3; `location.currentMowProgress` 9905→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "528.75"→"532.5"; `location.subtotalArea` "532.5"→"480.81"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-16T11:56:40.601000Z | `17`→`18` | `location.currentMowProgress` 9908→0; `location.subtotalArea` "532.45"→"503.25"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T06:03:07.875000Z | `18`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→76; `location.subtotalArea` "532.87"→"333.09"; `location.type` 2→1; `location.type` 3→2 |
| 2026-08-17T06:03:47.952000Z | `14`→`2` | `location.action` -1→8; `location.currentMowProgress` 10000→160; `location.mowingPercentage` 76→77; `location.subtotalArea` "333.09"→"334.71"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T10:42:40.634000Z | `2`→`27` | `location.currentMowProgress` 9933→28; `location.mowingPercentage` 99→100; `location.subtotalArea` "434.09"→"428.06"; `location.type` 1→2; `location.type` 2→1; `location.type` 3→1 |
| 2026-08-17T10:48:21.682000Z | `27`→`14` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9229→10000; `location.subtotalArea` "433.79"→"433.83"; `location.subtotalArea` "433.83"→"344.06"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-17T11:30:37.563000Z | `14`→`28` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→2; `location.currentMowProgress` 9905→10000; `location.subtotalArea` "432.85"→"433.68"; `location.subtotalArea` "433.68"→"294.94"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-17T13:56:31.766000Z | `28`→`26` | `location.currentMowProgress` 9911→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "432.07"→"416.96"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T14:08:34.797000Z | `26`→`17` | `location.currentMowProgress` 9927→0; `location.subtotalArea` "432.95"→"380.93"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T14:35:31.634000Z | `17`→`18` | `location.currentMowProgress` 9957→0; `location.subtotalArea` "432.51"→"403.06"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T18:27:47.180000Z | `18`→`0` | `location.currentMowProgress` 1437→0; `location.mowingPercentage` 100→94; `location.subtotalArea` "407.3"→"407.43"; `location.type` 1→2; `location.type` 1→4; `location.type` 2→4; `location.type` 4→1; `location.vehicleState` 1→4 |
| 2026-08-17T18:29:28.531000Z | `0`→`12` | `location.currentMowProgress` 0→158; `location.mowingPercentage` 94→1; `location.subtotalArea` "407.43"→"1.6"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T05:02:46.527000Z | `12`→`18` | `location.action` -1→8; `location.currentMowProgress` 3707→1589; `location.mowingPercentage` 37→94; `location.subtotalArea` "37.63"→"401.96"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T05:19:29.564000Z | `18`→`2` | `location.currentMowProgress` 10000→0; `location.subtotalArea` "426.79"→"325.14"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T06:06:24.502000Z | `2`→`14` | `location.action` 5→-1; `location.currentMowProgress` 9919→0; `location.subtotalArea` "425.71"→"336.82"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1; `location.type` 3→1 |
| 2026-08-18T06:46:06.463000Z | `14`→`28` | `location.action` 5→8; `location.currentMowProgress` 10000→100; `location.subtotalArea` "288.3"→"289.71"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T09:08:08.490000Z | `28`→`26` | `location.currentMowProgress` 9929→0; `location.subtotalArea` "425.69"→"410.29"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T09:19:35.395000Z | `26`→`17` | `location.action` -1→5; `location.currentMowProgress` 9872→2; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.22"→"374.65"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T11:14:31.807000Z | `17`→`28` | `location.action` 5→8; `location.currentMowProgress` 10000→983; `location.mowingPercentage` 100→70; `location.subtotalArea` "426.46"→"302.16"; `location.type` 1→2 |
| 2026-08-19T08:37:34.091000Z | `28`→`14` | `location.action` 8→-1; `location.currentMowProgress` 983→10000; `location.mowingPercentage` 70→98; `location.subtotalArea` "302.16"→"426.46"; `location.type` 2→4; `location.type` 4→1; `location.type` 4→2; `location.vehicleState` 4→5 |
| 2026-08-19T10:29:44.270000Z | `14`→`27` | `location.action` -1→8; `location.currentMowProgress` 10000→235; `location.subtotalArea` "426.46"→"426.62"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T10:34:37.252000Z | `27`→`18` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 9853→9958; `location.currentMowProgress` 9958→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "433.1"→"433.18"; `location.subtotalArea` "433.18"→"403.66"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-19T10:55:13.214000Z | `18`→`2` | `location.currentMowProgress` 9906→0; `location.subtotalArea` "432.88"→"331.74"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T12:49:39.006000Z | `2`→`14` | `location.action` 5→-1; `location.currentMowProgress` 9908→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "432.34"→"343.52"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T13:31:40.889000Z | `14`→`28` | `location.action` 5→-1; `location.currentMowProgress` 9922→0; `location.subtotalArea` "432.41"→"295.01"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T15:56:06.176000Z | `28`→`26` | `location.action` 5→8; `location.currentMowProgress` 10000→369; `location.subtotalArea` "417.1"→"417.69"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T16:06:41.201000Z | `26`→`17` | `location.currentMowProgress` 9825→0; `location.subtotalArea` "432.97"→"381.42"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T16:39:33.454000Z | `17`→`27` | `location.currentMowProgress` 10000→0; `location.subtotalArea` "433.27"→"426.55"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T04:16:14.588000Z | `27`→`12` | `location.action` 8→5; `location.currentMowProgress` 5263→3803; `location.mowingPercentage` 100→87; `location.subtotalArea` "430.09"→"468.7"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T04:56:09.593000Z | `12`→`27` | `location.currentMowProgress` 9900→5263; `location.subtotalArea` "530.18"→"531.12"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T07:01:28.442000Z | `27`→`17` | `location.currentMowProgress` 10000→7209; `location.mowingPercentage` 100→15; `location.subtotalArea` "534.09"→"67.03"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T07:11:58.585000Z | `17`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→152; `location.subtotalArea` "81.6"→"82.96"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T07:53:48.491000Z | `14`→`2` | `location.currentMowProgress` 9921→0; `location.subtotalArea` "170.77"→"171.47"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T10:03:41.492000Z | `2`→`28` | `location.currentMowProgress` 9901→0; `location.subtotalArea` "271.97"→"272.96"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T12:20:02.941000Z | `28`→`26` | `location.currentMowProgress` 9900→0; `location.mowingPercentage` 95→96; `location.subtotalArea` "409.48"→"410.6"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T02:41:08.061000Z | `26`→`28` | `location.action` 5→-1; `location.currentMowProgress` 10000→9746; `location.mowingPercentage` 100→95; `location.subtotalArea` "426.82"→"407.22"; `location.type` 1→3; `location.type` 3→2 |
| 2026-08-21T02:41:50.236000Z | `28`→`0` | `location.currentMowProgress` 9746→0; `location.mowingPercentage` 95→0; `location.subtotalArea` "407.22"→"0.0"; `location.type` 2→4; `location.type` 3→2; `location.type` 4→3 |
| 2026-08-21T05:00:13.371000Z | `0`→`14` | `location.currentMowProgress` 0→10000; `location.mowingPercentage` 0→93; `location.subtotalArea` "0.0"→"397.41"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-21T05:02:13.429000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→231; `location.subtotalArea` "397.41"→"398.09"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T05:18:08.476000Z | `18`→`17` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9922→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.8"→"427.02"; `location.subtotalArea` "427.02"→"374.83"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-21T05:44:02.336000Z | `17`→`14` | `location.action` 5→-1; `location.currentMowProgress` 9919→0; `location.subtotalArea` "425.85"→"336.38"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T06:29:18.408000Z | `14`→`2` | `location.currentMowProgress` 9906→3; `location.subtotalArea` "425.43"→"324.82"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T08:44:37.475000Z | `2`→`28` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9917→10000; `location.subtotalArea` "425.45"→"426.3"; `location.subtotalArea` "426.3"→"288.67"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-21T11:02:01.367000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 9901→0; `location.subtotalArea` "425.99"→"410.95"; `location.type` 1→2; `location.type` 2→1; `location.type` 4→1 |
| 2026-08-22T05:00:35.153000Z | `26`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→93; `location.subtotalArea` "427.07"→"397.46"; `location.type` 2→1; `location.type` 3→2 |
| 2026-08-22T05:02:35.120000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→206; `location.subtotalArea` "397.46"→"398.07"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T05:17:48.002000Z | `18`→`17` | `location.currentMowProgress` 9928→3; `location.mowingPercentage` 99→100; `location.subtotalArea` "427.07"→"375.88"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T05:42:38.056000Z | `17`→`14` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9904→10000; `location.subtotalArea` "426.78"→"427.27"; `location.subtotalArea` "427.27"→"337.37"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-22T06:24:41.068000Z | `14`→`2` | `location.currentMowProgress` 10000→0; `location.subtotalArea` "426.79"→"325.27"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T08:37:47.278000Z | `2`→`28` | `location.action` 5→-1; `location.currentMowProgress` 9912→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.51"→"287.86"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T10:46:13.602000Z | `28`→`26` | `location.action` 5→8; `location.currentMowProgress` 10000→329; `location.subtotalArea` "410.81"→"411.33"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T16:27:53.456000Z | `26`→`0` | `location.currentMowProgress` 10000→0; `location.type` 1→4; `location.type` 2→4; `location.type` 4→2; `location.type` 4→3; `location.vehicleState` 2→4 |
| 2026-08-22T16:29:18.727000Z | `0`→`12` | `location.action` 5→8; `location.currentMowProgress` 0→116; `location.mowingPercentage` 100→1; `location.subtotalArea` "426.84"→"1.17"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T05:00:23.278000Z | `12`→`14` | `location.action` 5→-1; `location.mowingPercentage` 99→93; `location.subtotalArea` "101.99"→"397.02"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-23T05:02:23.403000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→162; `location.subtotalArea` "397.02"→"397.5"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T05:20:06.361000Z | `18`→`17` | `location.currentMowProgress` 9911→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.41"→"375.2"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T05:43:25.328000Z | `17`→`14` | `location.currentMowProgress` 9912→0; `location.subtotalArea` "426.58"→"337.57"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T06:22:32.336000Z | `14`→`2` | `location.currentMowProgress` 9903→0; `location.subtotalArea` "426.42"→"326.19"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T08:29:01.428000Z | `2`→`28` | `location.action` 5→-1; `location.currentMowProgress` 9900→2; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.62"→"288.59"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T09:33:32.429000Z | `28`→`26` | `location.currentMowProgress` 9905→0; `location.subtotalArea` "425.04"→"409.95"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T09:46:39.739000Z | `26`→`2` | `location.currentMowProgress` 5622→5628; `location.mowingPercentage` 100→89; `location.subtotalArea` "419.11"→"383.19"; `location.type` 2→3; `location.type` 4→2 |
| 2026-08-23T10:55:06.789000Z | `2`→`0` | `location.action` -1→5; `location.currentMowProgress` 5628→0; `location.mowingPercentage` 89→100; `location.subtotalArea` "383.19"→"419.28"; `location.type` 1→4; `location.type` 2→1; `location.type` 4→2; `location.type` 4→3; `location.vehicleState` 2→4 |
| 2026-08-23T10:57:11.833000Z | `0`→`26` | `location.action` 5→-1; `location.currentMowProgress` 0→5844; `location.currentMowProgress` 5844→5924; `location.mowingPercentage` 100→98; `location.subtotalArea` "419.28"→"419.47"; `location.subtotalArea` "419.47"→"419.59"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-24T05:00:19.009000Z | `26`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→93; `location.subtotalArea` "426.21"→"396.62"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T05:02:29.086000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→249; `location.subtotalArea` "396.62"→"397.36"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T05:20:06.157000Z | `18`→`17` | `location.action` 5→-1; `location.currentMowProgress` 9921→2; `location.subtotalArea` "426.0"→"374.43"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T05:46:32.061000Z | `17`→`14` | `location.currentMowProgress` 9913→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.88"→"336.61"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T06:22:24.990000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 9914→0; `location.subtotalArea` "425.53"→"324.83"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T08:19:52.651000Z | `2`→`28` | `location.action` 5→-1; `location.currentMowProgress` 9943→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.62"→"288.72"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T09:24:01.638000Z | `28`→`26` | `location.currentMowProgress` 9901→0; `location.subtotalArea` "424.66"→"409.51"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T09:41:25.798000Z | `26`→`2` | `location.action` 5→-1; `location.currentMowProgress` 10000→6618; `location.mowingPercentage` 100→92; `location.subtotalArea` "425.64"→"391.18"; `location.type` 1→2 |
| 2026-08-24T23:46:40.642000Z | `2`→`0` | `location.currentMowProgress` 6618→0; `location.mowingPercentage` 92→0; `location.subtotalArea` "391.18"→"0.0"; `location.type` 2→4; `location.type` 3→2; `location.type` 4→3 |
| 2026-08-25T05:00:05.301000Z | `0`→`14` | `location.currentMowProgress` 0→10000; `location.mowingPercentage` 0→93; `location.subtotalArea` "0.0"→"396.06"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-25T05:02:05.375000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→144; `location.subtotalArea` "396.06"→"396.48"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T05:17:27.664000Z | `18`→`0` | `location.action` -1→5; `location.currentMowProgress` 9947→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.49"→"373.71"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T05:18:15.440000Z | `0`→`17` | `location.action` 5→8; `location.currentMowProgress` 0→171; `location.subtotalArea` "373.71"→"374.59"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T05:47:36.332000Z | `17`→`14` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9911→10000; `location.subtotalArea` "425.08"→"425.51"; `location.subtotalArea` "425.51"→"335.85"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-25T06:26:41.324000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 9906→0; `location.subtotalArea` "424.79"→"324.32"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T08:30:18.403000Z | `2`→`28` | `location.currentMowProgress` 9909→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "424.6"→"288.34"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T09:36:30.295000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 9903→0; `location.subtotalArea` "425.39"→"410.55"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T09:46:03.052000Z | `26`→`18` | `location.action` 8→-1; `location.currentMowProgress` 4337→0; `location.mowingPercentage` 100→93; `location.subtotalArea` "417.55"→"396.06"; `location.type` 3→2 |
| 2026-08-25T10:57:24.245000Z | `18`→`26` | `location.action` -1→8; `location.currentMowProgress` 0→4426; `location.mowingPercentage` 93→97; `location.subtotalArea` "396.06"→"417.69"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T05:00:26.745000Z | `26`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→93; `location.subtotalArea` "426.69"→"397.15"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1 |
| 2026-08-26T05:02:36.757000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→263; `location.subtotalArea` "397.15"→"397.9"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T05:19:01.765000Z | `18`→`17` | `location.currentMowProgress` 9944→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.73"→"375.07"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T05:47:32.736000Z | `17`→`14` | `location.currentMowProgress` 9929→0; `location.subtotalArea` "426.13"→"336.72"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1 |
| 2026-08-26T06:30:56.674000Z | `14`→`2` | `location.currentMowProgress` 9900→0; `location.subtotalArea` "425.6"→"325.43"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T08:42:33.657000Z | `2`→`28` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9906→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.15"→"427.08"; `location.subtotalArea` "427.08"→"288.75"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-26T11:02:30.439000Z | `28`→`26` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9905→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.88"→"427.06"; `location.subtotalArea` "427.06"→"410.91"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-27T05:10:24.062000Z | `26`→`18` | `location.currentMowProgress` 10000→5523; `location.mowingPercentage` 100→96; `location.subtotalArea` "426.97"→"413.56"; `location.type` 1→2; `location.type` 2→1; `location.vehicleState` 1→4 |
| 2026-08-27T05:19:24.433000Z | `18`→`17` | `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9925→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.56"→"426.78"; `location.subtotalArea` "426.78"→"375.36"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-27T05:45:56.040000Z | `17`→`14` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9900→10000; `location.subtotalArea` "426.83"→"427.34"; `location.subtotalArea` "427.34"→"337.56"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-27T06:31:07.981000Z | `14`→`2` | `location.currentMowProgress` 9905→3; `location.subtotalArea` "426.75"→"325.95"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T08:46:32.894000Z | `2`→`0` | `location.action` -1→5; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9902→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.29"→"427.46"; `location.subtotalArea` "427.46"→"289.15"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T08:47:52.962000Z | `0`→`28` | `location.action` 5→8; `location.currentMowProgress` 0→143; `location.subtotalArea` "289.15"→"291.17"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T11:02:28.186000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9901→10000; `location.mowingPercentage` 100→99; `location.subtotalArea` "426.12"→"428.29"; `location.subtotalArea` "428.29"→"412.23"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-28T05:40:11.062000Z | `26`→`17` | `location.currentMowProgress` 10000→9271; `location.subtotalArea` "428.43"→"424.95"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T05:44:20.096000Z | `17`→`14` | `location.currentMowProgress` 9901→0; `location.subtotalArea` "428.26"→"338.76"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T06:26:14.008000Z | `14`→`2` | `location.currentMowProgress` 9920→0; `location.subtotalArea` "427.99"→"327.15"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T08:39:11.599000Z | `2`→`28` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9901→10000; `location.subtotalArea` "427.65"→"428.62"; `location.subtotalArea` "428.62"→"289.48"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-28T13:07:30.851000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 9912→0; `location.subtotalArea` "426.61"→"411.6"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T13:24:21.331000Z | `26`→`28` | `location.action` 5→-1; `location.currentMowProgress` 10000→5937; `location.mowingPercentage` 99→87; `location.subtotalArea` "427.59"→"369.72"; `location.type` 3→2 |
| 2026-08-29T01:43:51.539000Z | `28`→`0` | `location.currentMowProgress` 5937→0; `location.mowingPercentage` 87→100; `location.subtotalArea` "369.72"→"0.0"; `location.type` 2→3; `location.type` 3→4; `location.type` 4→2 |
| 2026-08-29T05:00:09.647000Z | `0`→`14` | `location.currentMowProgress` 0→10000; `location.mowingPercentage` 100→93; `location.subtotalArea` "0.0"→"397.85"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-29T05:02:09.569000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→206; `location.subtotalArea` "397.85"→"398.46"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T05:20:49.652000Z | `18`→`17` | `location.action` 5→8; `location.currentMowProgress` 10000→167; `location.mowingPercentage` 99→100; `location.subtotalArea` "375.29"→"376.15"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T05:42:33.714000Z | `17`→`14` | `location.currentMowProgress` 9911→0; `location.subtotalArea` "426.76"→"337.23"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T06:21:53.548000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 9905→0; `location.subtotalArea` "426.08"→"325.49"; `location.type` 1→4; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-29T08:26:43.146000Z | `2`→`28` | `location.currentMowProgress` 9918→2; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.99"→"288.49"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T09:33:34.174000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 9900→0; `location.subtotalArea` "424.42"→"409.6"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T05:39:55.190000Z | `26`→`17` | `location.action` 5→-1; `location.currentMowProgress` 10000→7461; `location.subtotalArea` "425.69"→"413.1"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T05:47:27.181000Z | `17`→`14` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9929→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.06"→"426.43"; `location.subtotalArea` "426.43"→"336.71"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-30T06:24:01.073000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 9923→0; `location.subtotalArea` "425.57"→"324.97"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T06:53:58.426000Z | `2`→`18` | `location.action` 5→-1; `location.currentMowProgress` 6402→0; `location.mowingPercentage` 100→93; `location.subtotalArea` "389.56"→"396.1"; `location.type` 3→2 |
| 2026-08-30T08:01:20.037000Z | `18`→`0` | `location.action` -1→5; `location.mowingPercentage` 93→100; `location.subtotalArea` "396.1"→"389.58"; `location.type` 1→2; `location.type` 2→4; `location.type` 3→4; `location.type` 4→1; `location.vehicleState` 2→4 |
| 2026-08-30T08:02:15.611000Z | `0`→`2` | `location.currentMowProgress` 0→6502; `location.mowingPercentage` 100→91; `location.subtotalArea` "389.58"→"390.56"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T08:19:15.621000Z | `2`→`28` | `location.currentMowProgress` 9902→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.53"→"289.3"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T09:26:20.464000Z | `28`→`26` | `location.currentMowProgress` 9918→0; `location.subtotalArea` "425.65"→"410.31"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T09:43:36.525000Z | `26`→`2` | `location.action` 5→-1; `location.currentMowProgress` 10000→6404; `location.mowingPercentage` 100→91; `location.subtotalArea` "426.52"→"389.58"; `location.type` 1→2 |
| 2026-08-31T02:13:34.371000Z | `2`→`0` | `location.currentMowProgress` 6404→0; `location.mowingPercentage` 91→100; `location.subtotalArea` "389.58"→"0.0"; `location.type` 2→4; `location.type` 3→2; `location.type` 4→3 |
| 2026-08-31T04:59:59.293000Z | `0`→`14` | `location.currentMowProgress` 0→10000; `location.mowingPercentage` 100→93; `location.subtotalArea` "0.0"→"396.73"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-31T05:01:59.439000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→177; `location.subtotalArea` "396.73"→"397.25"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T05:18:59.281000Z | `18`→`17` | `location.action` 5→8; `location.currentMowProgress` 10000→160; `location.subtotalArea` "374.07"→"374.89"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T05:46:19.334000Z | `17`→`14` | `location.currentMowProgress` 9923→0; `location.subtotalArea` "425.35"→"336.19"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T06:25:19.275000Z | `14`→`2` | `location.action` -1→5; `location.currentMowProgress` 10000→0; `location.subtotalArea` "425.88"→"324.41"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T06:54:24.628000Z | `2`→`18` | `location.action` 5→-1; `location.currentMowProgress` 5700→0; `location.mowingPercentage` 100→93; `location.subtotalArea` "382.21"→"396.73"; `location.type` 3→2 |
| 2026-08-31T08:02:41.091000Z | `18`→`0` | `location.mowingPercentage` 93→100; `location.subtotalArea` "396.73"→"383.11"; `location.type` 1→2; `location.type` 1→4; `location.type` 2→4; `location.type` 4→1; `location.type` 4→3; `location.vehicleState` 2→4 |
| 2026-08-31T08:03:26.634000Z | `0`→`2` | `location.action` -1→5; `location.currentMowProgress` 0→5817; `location.mowingPercentage` 100→90; `location.subtotalArea` "383.11"→"383.39"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T08:28:50.562000Z | `2`→`28` | `location.action` 5→-1; `location.currentMowProgress` 9902→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "424.53"→"288.4"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T09:34:11.503000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9901→10000; `location.subtotalArea` "424.71"→"425.39"; `location.subtotalArea` "425.39"→"409.19"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-01T05:24:15.734000Z | `26`→`17` | `location.action` 5→-1; `location.currentMowProgress` 10000→2802; `location.subtotalArea` "425.37"→"388.12"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T05:47:26.614000Z | `17`→`14` | `location.currentMowProgress` 10000→0; `location.subtotalArea` "425.44"→"335.76"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T06:30:48.587000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.subtotalArea` "425.47"→"324.39"; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-01T08:40:49.087000Z | `2`→`28` | `location.currentMowProgress` 9908→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "424.68"→"288.63"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T11:00:42.185000Z | `28`→`26` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9905→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.98"→"427.23"; `location.subtotalArea` "427.23"→"411.04"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-01T11:18:13.582000Z | `26`→`28` | `location.action` 5→-1; `location.currentMowProgress` 10000→9762; `location.mowingPercentage` 100→99; `location.subtotalArea` "427.09"→"423.62"; `location.type` 3→2 |
| 2026-09-02T05:47:06.685000Z | `28`→`14` | `location.action` -1→8; `location.currentMowProgress` 9762→169; `location.mowingPercentage` 99→100; `location.subtotalArea` "423.62"→"339.19"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T06:30:22.663000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 9900→3; `location.subtotalArea` "426.58"→"326.26"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T08:45:05.357000Z | `2`→`28` | `location.action` 5→-1; `location.currentMowProgress` 9901→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.72"→"289.17"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T11:02:09.406000Z | `28`→`26` | `location.currentMowProgress` 9915→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "427.5"→"412.56"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T23:17:35.878000Z | `26`→`28` | `location.currentMowProgress` 10000→9259; `location.mowingPercentage` 100→97; `location.subtotalArea` "428.65"→"418.35"; `location.type` 1→2 |
| 2026-09-03T01:03:38.743000Z | `28`→`0` | `location.action` 5→-1; `location.currentMowProgress` 9259→0; `location.mowingPercentage` 97→100; `location.subtotalArea` "418.35"→"0.0"; `location.type` 2→3; `location.type` 3→4; `location.type` 4→2 |
| 2026-09-03T05:00:00.576000Z | `0`→`14` | `location.currentMowProgress` 0→10000; `location.mowingPercentage` 100→93; `location.subtotalArea` "0.0"→"399.04"; `location.type` 2→1; `location.type` 4→2 |
| 2026-09-03T05:02:04.258000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→180; `location.subtotalArea` "399.04"→"399.58"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T05:17:33.687000Z | `18`→`17` | `location.currentMowProgress` 10000→3; `location.subtotalArea` "428.76"→"376.6"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T05:43:00.652000Z | `17`→`14` | `location.currentMowProgress` 9901→0; `location.subtotalArea` "428.06"→"338.77"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T06:25:03.668000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9909→10000; `location.subtotalArea` "427.63"→"428.42"; `location.subtotalArea` "428.42"→"326.88"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-03T08:37:45.846000Z | `2`→`28` | `location.currentMowProgress` 9913→0; `location.subtotalArea` "427.43"→"288.84"; `location.type` 1→2; `location.type` 1→4; `location.type` 2→1; `location.type` 4→1 |
| 2026-09-03T10:58:47.808000Z | `28`→`26` | `location.currentMowProgress` 9901→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.77"→"411.85"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T11:15:45.518000Z | `26`→`28` | `location.action` 5→-1; `location.currentMowProgress` 10000→9964; `location.mowingPercentage` 100→99; `location.subtotalArea` "427.97"→"427.66"; `location.type` 1→2 |
| 2026-09-03T16:35:35.790000Z | `28`→`0` | `location.action` -1→5; `location.currentMowProgress` 9964→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "427.66"→"427.97"; `location.type` 1→3; `location.type` 1→4; `location.type` 1→4; `location.type` 3→2; `location.type` 4→1; `location.type` 4→1; `location.vehicleState` 1→4 |
| 2026-09-03T16:37:01.081000Z | `0`→`12` | `location.action` 5→8; `location.currentMowProgress` 0→115; `location.mowingPercentage` 100→1; `location.subtotalArea` "427.97"→"1.16"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T05:00:30.480000Z | `12`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→93; `location.subtotalArea` "102.3"→"398.25"; `location.type` 2→1; `location.type` 4→2 |
| 2026-09-04T05:02:40.549000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→249; `location.subtotalArea` "398.25"→"398.98"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T05:21:35.519000Z | `18`→`17` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9915→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "427.68"→"427.89"; `location.subtotalArea` "427.89"→"375.91"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-04T05:46:47.260000Z | `17`→`14` | `location.currentMowProgress` 9913→0; `location.subtotalArea` "427.66"→"338.41"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T06:28:39.497000Z | `14`→`2` | `location.currentMowProgress` 9902→0; `location.subtotalArea` "427.32"→"326.78"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T08:36:48.793000Z | `2`→`28` | `location.currentMowProgress` 9924→2; `location.mowingPercentage` 99→100; `location.subtotalArea` "427.64"→"289.34"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T11:02:59.924000Z | `28`→`26` | `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9905→10000; `location.subtotalArea` "426.38"→"427.46"; `location.subtotalArea` "427.46"→"411.34"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T05:00:02.247000Z | `26`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→93; `location.subtotalArea` "427.37"→"397.73"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T05:02:12.191000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→249; `location.subtotalArea` "397.73"→"398.46"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T05:21:19.155000Z | `18`→`17` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→2; `location.currentMowProgress` 9900→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.96"→"427.23"; `location.subtotalArea` "427.23"→"375.09"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-05T05:49:31.291000Z | `17`→`14` | `location.currentMowProgress` 10000→0; `location.subtotalArea` "427.05"→"337.27"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T06:28:35.347000Z | `14`→`2` | `location.action` 5→-1; `location.currentMowProgress` 9914→0; `location.subtotalArea` "426.29"→"325.42"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T08:29:20.948000Z | `2`→`0` | `location.currentMowProgress` 9914→0; `location.subtotalArea` "425.79"→"288.46"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T08:30:21.115000Z | `0`→`28` | `location.action` 5→8; `location.currentMowProgress` 0→100; `location.subtotalArea` "288.46"→"289.88"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T11:05:21.112000Z | `28`→`26` | `location.action` 5→-1; `location.currentMowProgress` 9911→0; `location.mowingPercentage` 99→100; `location.subtotalArea` "426.94"→"412.23"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T04:59:30.605000Z | `26`→`14` | `location.action` 5→-1; `location.mowingPercentage` 100→93; `location.subtotalArea` "428.48"→"398.98"; `location.type` 2→1; `location.type` 3→2 |
| 2026-09-06T05:01:40.745000Z | `14`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→282; `location.subtotalArea` "398.98"→"399.82"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T05:18:18.650000Z | `18`→`17` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9948→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "428.4"→"428.53"; `location.subtotalArea` "428.53"→"376.56"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T05:48:39.689000Z | `17`→`14` | `location.currentMowProgress` 9908→0; `location.subtotalArea` "428.06"→"338.73"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T06:30:40.547000Z | `14`→`2` | `location.currentMowProgress` 9906→0; `location.subtotalArea` "427.29"→"326.93"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T08:35:27.975000Z | `2`→`28` | `location.currentMowProgress` 9905→0; `location.subtotalArea` "427.17"→"288.28"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T01:16:38.131000Z | `28`→`0` | `location.action` 5→-1; `location.currentMowProgress` 9569→0; `location.mowingPercentage` 98→99; `location.subtotalArea` "420.78"→"0.0"; `location.type` 2→4; `location.type` 3→2; `location.type` 4→3 |
| 2026-09-07T05:01:27.319000Z | `0`→`28` | `location.action` -1→5; `location.currentMowProgress` 0→9800; `location.subtotalArea` "0.0"→"424.02"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T05:03:53.217000Z | `28`→`26` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9907→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "425.5"→"426.59"; `location.subtotalArea` "426.59"→"410.34"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T05:18:17.268000Z | `26`→`18` | `location.action` 5→8; `location.currentMowProgress` 10000→260; `location.subtotalArea` "396.79"→"397.56"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T05:35:53.243000Z | `18`→`17` | `location.currentMowProgress` 9910→0; `location.subtotalArea` "426.23"→"374.55"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T06:05:51.372000Z | `17`→`14` | `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.subtotalArea` "426.35"→"336.97"; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-07T06:51:27.140000Z | `14`→`2` | `location.currentMowProgress` 9916→0; `location.subtotalArea` "426.19"→"325.78"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T17:36:03.184000Z | `2`→`0` | `location.action` -1→5; `location.currentMowProgress` 895→0; `location.mowingPercentage` 78→100; `location.subtotalArea` "334.81"→"426.87"; `location.type` 1→4; `location.type` 3→1; `location.type` 3→4; `location.type` 4→2; `location.type` 4→3; `location.vehicleState` 1→4 |
| 2026-09-07T17:37:38.590000Z | `0`→`12` | `location.action` 5→8; `location.currentMowProgress` 0→150; `location.mowingPercentage` 100→1; `location.subtotalArea` "426.87"→"1.51"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T20:57:12.539000Z | `12`→`0` | `location.action` 5→-1; `location.currentMowProgress` 4702→0; `location.subtotalArea` "47.38"→"47.51"; `location.type` 1→2; `location.type` 2→3; `location.type` 3→1 |
| 2026-09-08T06:17:21.611000Z | `0`→`12` | `location.action` -1→5; `location.currentMowProgress` 0→4811; `location.mowingPercentage` 47→61; `location.subtotalArea` "47.51"→"343.52"; `location.type` 1→2 |
| 2026-09-08T06:57:21.565000Z | `12`→`28` | `location.action` -1→8; `location.currentMowProgress` 10000→134; `location.subtotalArea` "395.72"→"397.86"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T07:02:29.468000Z | `0`→`24` | `location.action` -1→8; `location.currentMowProgress` 0→167; `location.subtotalArea` "100.36"→"100.66"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T07:15:40.278000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→191; `location.subtotalArea` "93.72"→"94.16"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T07:41:19.493000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→201; `location.mowingPercentage` 72→73; `location.subtotalArea` "84.93"→"85.56"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T08:07:10.015000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→141; `location.subtotalArea` "74.46"→"74.99"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-11T16:32:23.923000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→85; `location.type` 2→3; `location.type` 3→2 |
| 2026-08-11T16:33:19.700000Z | `0`→`58` | `location.action` -1→8; `location.currentMowProgress` 0→467; `location.mowingPercentage` 85→4; `location.subtotalArea` "117.88"→"0.82"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T00:42:10.452000Z | `58`→`0` | `location.action` 5→-1; `location.currentMowProgress` 1909→0; `location.mowingPercentage` 19→86; `location.subtotalArea` "3.68"→"99.52"; `location.type` 3→2; `location.type` 4→3 |
| 2026-08-12T07:02:55.282000Z | `0`→`58` | `location.action` -1→5; `location.currentMowProgress` 0→2184; `location.mowingPercentage` 88→89; `location.subtotalArea` "121.59"→"121.97"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T07:16:56.392000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→383; `location.mowingPercentage` 87→88; `location.subtotalArea` "119.37"→"120.1"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T07:32:05.587000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→124; `location.subtotalArea` "112.81"→"113.11"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T07:58:06.022000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→213; `location.mowingPercentage` 76→77; `location.subtotalArea` "103.07"→"103.7"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-12T08:25:25.241000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→161; `location.subtotalArea` "92.39"→"93.05"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T06:59:47.548000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→85; `location.subtotalArea` "135.76"→"99.23"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T07:02:05.346000Z | `0`→`24` | `location.action` -1→8; `location.currentMowProgress` 0→168; `location.subtotalArea` "99.23"→"99.45"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T07:17:55.340000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→254; `location.subtotalArea` "93.71"→"94.29"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-13T07:45:35.350000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→186; `location.mowingPercentage` 72→73; `location.subtotalArea` "84.29"→"84.88"; `location.type` 1→2 |
| 2026-08-13T08:12:35.760000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→161; `location.subtotalArea` "73.62"→"74.32"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T07:00:13.841000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→86; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T07:02:42.870000Z | `0`→`58` | `location.action` -1→8; `location.currentMowProgress` 0→121; `location.subtotalArea` "116.93"→"117.12"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T07:18:22.917000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→124; `location.subtotalArea` "118.19"→"118.41"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T07:36:22.921000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→219; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.37"→"112.81"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-14T08:04:02.838000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→198; `location.subtotalArea` "103.48"→"104.11"; `location.type` 1→2 |
| 2026-08-14T08:28:23.911000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→122; `location.subtotalArea` "92.98"→"93.55"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T07:00:01.756000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→85; `location.subtotalArea` "136.48"→"100.11"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T07:01:50.830000Z | `0`→`24` | `location.action` -1→8; `location.currentMowProgress` 0→104; `location.subtotalArea` "100.11"→"100.29"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T07:18:00.861000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→304; `location.mowingPercentage` 99→80; `location.subtotalArea` "117.7"→"94.53"; `location.type` 1→2 |
| 2026-08-15T07:45:41.422000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→199; `location.mowingPercentage` 72→73; `location.subtotalArea` "84.61"→"85.2"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-15T08:11:01.541000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→255; `location.subtotalArea` "73.86"→"74.92"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-16T07:00:08.556000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→85; `location.subtotalArea` "117.22"→"99.62"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-16T07:02:47.449000Z | `0`→`24` | `location.action` -1→8; `location.currentMowProgress` 0→125; `location.subtotalArea` "99.62"→"99.84"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-16T07:16:58.552000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→204; `location.subtotalArea` "93.71"→"94.19"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-16T07:42:47.540000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→187; `location.mowingPercentage` 72→73; `location.subtotalArea` "83.98"→"84.57"; `location.type` 1→2 |
| 2026-08-16T08:07:07.444000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→257; `location.subtotalArea` "73.38"→"74.4"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1; `location.type` 3→1 |
| 2026-08-17T09:47:10.782000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→86; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T09:49:30.852000Z | `0`→`58` | `location.action` -1→8; `location.currentMowProgress` 0→340; `location.subtotalArea` "116.99"→"117.44"; `location.type` 1→2 |
| 2026-08-17T10:50:40.704000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→377; `location.subtotalArea` "117.44"→"118.1"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T11:03:50.695000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→112; `location.subtotalArea` "112.12"→"112.23"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T11:32:10.193000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→185; `location.subtotalArea` "102.76"→"103.28"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-17T12:01:10.190000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→122; `location.mowingPercentage` 67→68; `location.subtotalArea` "92.05"→"92.5"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T07:00:33.182000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→86; `location.subtotalArea` "135.41"→"117.21"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T07:02:43.028000Z | `0`→`58` | `location.action` -1→8; `location.currentMowProgress` 0→190; `location.mowingPercentage` 86→87; `location.subtotalArea` "117.21"→"117.47"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T07:19:43.118000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→398; `location.subtotalArea` "118.34"→"118.77"; `location.type` 1→2 |
| 2026-08-18T07:34:53.020000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→157; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.53"→"112.9"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-18T08:02:33.093000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→198; `location.subtotalArea` "103.76"→"104.39"; `location.type` 1→2 |
| 2026-08-18T08:30:23.961000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→255; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.35"→"94.46"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T10:42:00.891000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→86; `location.subtotalArea` "136.91"→"118.08"; `location.type` 1→2; `location.type` 2→1; `location.type` 4→1; `location.vehicleState` 1→4 |
| 2026-08-19T10:43:53.339000Z | `0`→`58` | `location.action` -1→8; `location.currentMowProgress` 0→343; `location.subtotalArea` "118.08"→"118.68"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T11:02:23.261000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→390; `location.subtotalArea` "118.8"→"119.24"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T11:18:43.347000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→152; `location.subtotalArea` "112.44"→"112.73"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T12:26:54.815000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→163; `location.subtotalArea` "102.48"→"102.88"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T12:53:53.319000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→273; `location.mowingPercentage` 67→68; `location.subtotalArea` "90.67"→"91.78"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-19T23:56:57.578000Z | `1`→`0` | `location.action` 5→-1; `location.currentMowProgress` 2223→0; `location.mowingPercentage` 74→70; `location.subtotalArea` "100.19"→"78.42"; `location.type` 3→2; `location.type` 4→3 |
| 2026-08-20T07:01:54.971000Z | `0`→`1` | `location.action` -1→5; `location.currentMowProgress` 0→2508; `location.mowingPercentage` 70→76; `location.subtotalArea` "78.42"→"101.37"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T07:31:43.275000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→225; `location.subtotalArea` "115.58"→"115.95"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T07:47:13.316000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→227; `location.mowingPercentage` 86→87; `location.subtotalArea` "116.92"→"117.32"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T08:03:33.257000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→253; `location.mowingPercentage` 99→83; `location.subtotalArea` "134.29"→"111.86"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-20T08:32:13.961000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→141; `location.mowingPercentage` 76→77; `location.subtotalArea` "102.42"→"102.86"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T07:00:36.496000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "135.02"→"91.79"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T07:01:07.343000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→209; `location.subtotalArea` "91.79"→"92.69"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T07:37:58.086000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→221; `location.subtotalArea` "116.37"→"116.75"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T07:52:57.203000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→478; `location.subtotalArea` "117.85"→"118.57"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T08:09:06.866000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→158; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.66"→"113.1"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-21T08:37:46.553000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→165; `location.mowingPercentage` 76→77; `location.subtotalArea` "103.5"→"104.02"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T07:00:11.500000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "135.56"→"92.03"; `location.type` 2→1; `location.type` 3→2 |
| 2026-08-22T07:00:31.221000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→208; `location.subtotalArea` "92.03"→"92.93"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T07:34:49.739000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→284; `location.subtotalArea` "116.54"→"116.96"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T07:51:19.767000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→104; `location.subtotalArea` "117.62"→"117.8"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T08:06:40.719000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→373; `location.mowingPercentage` 82→83; `location.subtotalArea` "111.87"→"112.75"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-22T08:31:09.634000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→128; `location.subtotalArea` "102.91"→"103.27"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T06:59:56.683000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "135.72"→"92.35"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T07:00:05.381000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→191; `location.subtotalArea` "92.35"→"93.0"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T07:35:15.424000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→101; `location.subtotalArea` "117.05"→"117.17"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T07:52:45.991000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→502; `location.subtotalArea` "118.16"→"118.96"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T08:06:15.387000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→297; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.73"→"113.39"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-23T08:33:15.329000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→137; `location.subtotalArea` "103.78"→"104.18"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T07:00:31.466000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "136.72"→"93.34"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T07:00:41.277000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→171; `location.subtotalArea` "93.34"→"93.79"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T07:35:01.878000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→220; `location.currentMowProgress` 1044→482; `location.currentMowProgress` 220→823; `location.currentMowProgress` 482→1245; `location.currentMowProgress` 823→1044; `location.mowingPercentage` 86→87; `location.mowingPercentage` 86→88; `location.mowingPercentage` 87→86; `location.subtotalArea` "117.82"→"118.24"; `location.subtotalArea` "118.24"→"119.4"; `location.subtotalArea` "118.76"→"120.15"; `location.subtotalArea` "119.4"→"119.59"; `location.subtotalArea` "119.59"→"118.76"; `location.type` 1→2; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-24T07:51:41.214000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→378; `location.subtotalArea` "118.98"→"119.42"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T08:06:41.144000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→390; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.76"→"113.68"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-24T08:33:01.411000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→198; `location.subtotalArea` "103.69"→"104.32"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T07:00:12.714000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "136.59"→"93.23"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T07:00:32.650000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→161; `location.subtotalArea` "93.23"→"93.76"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T07:37:02.555000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→101; `location.subtotalArea` "117.79"→"117.94"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T07:54:12.639000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→373; `location.subtotalArea` "119.06"→"119.49"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T08:10:03.396000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→497; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.41"→"113.58"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-25T08:36:52.666000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→201; `location.mowingPercentage` 76→77; `location.subtotalArea` "103.55"→"104.15"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T07:00:09.235000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "136.3"→"92.98"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T07:00:18.927000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→172; `location.subtotalArea` "92.98"→"93.6"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T07:35:28.894000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→100; `location.subtotalArea` "117.45"→"117.64"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T07:50:48.955000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→380; `location.subtotalArea` "119.24"→"119.89"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T08:07:08.950000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→123; `location.subtotalArea` "112.74"→"113.07"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-26T08:34:29Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→126; `location.subtotalArea` "104.64"→"105.04"; `location.type` 1→2 |
| 2026-08-27T06:59:45.039000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.45"→"94.0"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T07:00:05.271000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→171; `location.subtotalArea` "94.0"→"94.49"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T07:35:05.878000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→200; `location.subtotalArea` "118.35"→"118.73"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T07:50:04.996000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→249; `location.subtotalArea` "119.74"→"120.17"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T08:07:15.135000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→308; `location.mowingPercentage` 81→82; `location.subtotalArea` "112.74"→"113.51"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-27T08:30:55.052000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→214; `location.mowingPercentage` 76→77; `location.subtotalArea` "104.55"→"105.23"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T06:59:42.056000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.35"→"93.99"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T07:00:01.612000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→171; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.99"→"94.65"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T07:31:51.134000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→324; `location.subtotalArea` "118.55"→"119.15"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T07:47:41.109000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→103; `location.subtotalArea` "119.76"→"120.12"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T08:03:21.805000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→317; `location.subtotalArea` "112.79"→"113.59"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-28T08:32:01.136000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→214; `location.mowingPercentage` 76→77; `location.subtotalArea` "103.17"→"103.8"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T06:59:57.273000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "136.0"→"92.5"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T07:00:17.193000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→171; `location.subtotalArea` "92.5"→"93.03"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T07:33:17.502000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→220; `location.subtotalArea` "117.0"→"117.38"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T07:50:27.772000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→499; `location.subtotalArea` "118.11"→"118.99"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T08:03:47.232000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→284; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.61"→"113.27"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-29T08:29:24.660000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→126; `location.mowingPercentage` 76→77; `location.subtotalArea` "104.76"→"105.12"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T06:59:49.013000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.73"→"94.46"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T06:59:57.456000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→171; `location.mowingPercentage` 68→69; `location.subtotalArea` "94.46"→"95.03"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T07:32:57.310000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→100; `location.subtotalArea` "119.13"→"119.32"; `location.type` 1→2 |
| 2026-08-30T07:50:47.436000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→231; `location.mowingPercentage` 99→87; `location.subtotalArea` "137.95"→"120.65"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T08:06:17.361000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→297; `location.subtotalArea` "112.96"→"113.66"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-30T08:30:57.384000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→137; `location.mowingPercentage` 76→77; `location.subtotalArea` "104.48"→"104.88"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T07:00:03.715000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.5"→"93.98"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T07:00:23.893000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→323; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.98"→"94.88"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T07:37:53.718000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→343; `location.subtotalArea` "118.49"→"118.91"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T07:55:23.704000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→123; `location.subtotalArea` "119.62"→"119.84"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T08:12:04.034000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→314; `location.subtotalArea` "112.69"→"113.46"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-31T08:38:49.499000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→137; `location.mowingPercentage` 76→77; `location.subtotalArea` "103.77"→"104.2"; `location.type` 1→2 |
| 2026-09-01T07:00:19.231000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "136.63"→"93.28"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T07:00:47.596000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→209; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.28"→"94.18"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T07:35:48.119000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→100; `location.subtotalArea` "117.94"→"118.13"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T07:51:09.366000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→207; `location.mowingPercentage` 99→87; `location.subtotalArea` "136.84"→"119.69"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T08:08:17.554000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→315; `location.subtotalArea` "112.68"→"113.45"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-01T08:34:07.641000Z | `14`→`13` | `location.currentMowProgress` 10000→137; `location.subtotalArea` "104.28"→"104.72"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T07:49:28.349000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.0"→"93.56"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T07:49:58.307000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→104; `location.currentMowProgress` 104→322; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.56"→"93.92"; `location.subtotalArea` "93.92"→"94.95"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-09-02T08:25:08.347000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→220; `location.subtotalArea` "118.18"→"118.78"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T08:40:09.598000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→209; `location.subtotalArea` "119.6"→"119.97"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T08:58:48.297000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→271; `location.subtotalArea` "112.84"→"113.35"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-02T09:24:18.422000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→190; `location.mowingPercentage` 99→77; `location.subtotalArea` "137.39"→"105.3"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T07:00:07.740000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.51"→"93.94"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T07:00:39.560000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→208; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.94"→"94.84"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T07:33:38.767000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→101; `location.subtotalArea` "118.64"→"118.83"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T07:49:37.756000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→166; `location.subtotalArea` "119.66"→"119.84"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T08:04:19.293000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→289; `location.subtotalArea` "112.74"→"113.4"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-03T08:28:27.849000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→287; `location.mowingPercentage` 76→77; `location.subtotalArea` "103.79"→"104.59"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T06:59:55.141000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "136.58"→"93.01"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T07:00:15.250000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→124; `location.subtotalArea` "93.01"→"93.37"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1 |
| 2026-09-04T07:34:33.914000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→342; `location.subtotalArea` "117.71"→"118.35"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T07:51:43.834000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→499; `location.subtotalArea` "118.94"→"119.66"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T08:05:03.881000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→367; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.76"→"113.64"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-04T08:28:33.871000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→186; `location.mowingPercentage` 76→77; `location.subtotalArea` "104.41"→"105.01"; `location.type` 1→2 |
| 2026-09-05T07:00:09.379000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.29"→"93.87"; `location.type` 1→2 |
| 2026-09-05T07:00:29.269000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→104; `location.subtotalArea` "93.87"→"94.19"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T07:38:09.237000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→340; `location.subtotalArea` "118.15"→"118.79"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T07:58:39.365000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→126; `location.subtotalArea` "119.4"→"119.62"; `location.type` 1→2 |
| 2026-09-05T08:14:09.346000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→323; `location.mowingPercentage` 99→83; `location.subtotalArea` "137.1"→"113.48"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-05T08:38:49.388000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→214; `location.mowingPercentage` 76→77; `location.subtotalArea` "103.51"→"104.18"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T06:59:44.443000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "136.41"→"93.23"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T07:00:13.296000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→209; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.23"→"94.13"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T07:38:18.009000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→160; `location.subtotalArea` "117.9"→"118.2"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T07:56:19.422000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→369; `location.subtotalArea` "119.03"→"119.69"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T08:13:28.023000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→308; `location.mowingPercentage` 82→83; `location.subtotalArea` "112.96"→"113.66"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-06T08:40:48.576000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→244; `location.subtotalArea` "104.52"→"105.2"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T07:00:19.244000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.51"→"93.92"; `location.type` 1→3; `location.type` 2→1; `location.type` 3→2 |
| 2026-09-07T07:00:49.713000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→209; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.92"→"94.82"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T09:09:49.184000Z | `1`→`58` | `location.currentMowProgress` 1608→2822; `location.mowingPercentage` 73→90; `location.subtotalArea` "100.87"→"123.8"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T09:22:39.201000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→227; `location.subtotalArea` "119.74"→"120.14"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T09:39:59.473000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→104; `location.subtotalArea` "112.85"→"113.1"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-07T10:09:09.452000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→232; `location.subtotalArea` "104.15"→"104.82"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-08T06:59:46.762000Z | `13`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→68; `location.subtotalArea` "137.14"→"93.7"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-08T07:41:31.245000Z | `0`→`1` | `location.action` -1→8; `location.currentMowProgress` 0→113; `location.currentMowProgress` 113→483; `location.currentMowProgress` 483→341; `location.mowingPercentage` 68→69; `location.subtotalArea` "93.7"→"94.06"; `location.subtotalArea` "94.06"→"95.74"; `location.subtotalArea` "95.74"→"95.09"; `location.type` 1→2; `location.type` 1→2; `location.type` 1→4; `location.type` 1→4; `location.type` 2→1; `location.type` 2→1; `location.type` 3→1; `location.type` 4→1; `location.type` 4→1; `location.vehicleState` 1→4 |
| 2026-09-08T08:16:46.784000Z | `1`→`58` | `location.action` -1→8; `location.currentMowProgress` 10000→180; `location.subtotalArea` "118.47"→"118.81"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-08T08:31:18.265000Z | `58`→`24` | `location.action` -1→8; `location.currentMowProgress` 10000→497; `location.subtotalArea` "119.95"→"120.57"; `location.type` 1→2; `location.type` 2→1 |
| 2026-09-08T08:47:46.811000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→273; `location.subtotalArea` "113.3"→"113.81"; `location.type` 1→2 |
| 2026-09-08T09:12:37.898000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→111; `location.mowingPercentage` 76→77; `location.subtotalArea` "105.16"→"105.52"; `location.type` 1→2; `location.type` 2→3; `location.type` 3→1 |

## Fahrtfolgen zwischen zwei `isDocked`-Beobachtungen

Eine Fahrtfolge ist hier rein formal eine komprimierte Folge von `isDocked` bis zum
nächsten `isDocked`. Unvollständige Folgen am Rand des Datenbestands fehlen.

| Folge | Häufigkeit |
|---|---:|
| `"isDocked" → "isRunning" → "isDocking" → "isDocked"` | 112 |
| `"isDocked" → "isIdel" → "isDocked"` | 89 |
| `"isDocked" → "Self-Checking" → "isDocked"` | 30 |
| `"isDocked" → "isDocking" → "isDocked"` | 10 |
| `"isDocked" → "inSoftwareUpdate" → "isDocked"` | 5 |
| `"isDocked" → "isMapping" → "isDocked"` | 4 |
| `"isDocked" → "isRunning" → "isLifted" → "isRunning" → "isDocking" → "isDocked"` | 2 |
| `"isDocked" → "isRunning" → "isPaused" → "isRunning" → "isDocking" → "isDocked"` | 2 |
| `"isDocked" → "inSoftwareUpdate" → "Self-Checking" → "isDocked"` | 1 |
| `"isDocked" → "isIdel" → "isLifted" → "isIdel" → "Self-Checking" → "isIdel" → "isMapping" → "isRunning" → "isMapping" → "isIdel" → "isRunning" → "isIdel" → "isRunning" → "isIdel" → "isMapping" → "isIdel" → "isRunning" → "isPaused" → "isRunning" → "isPaused" → "isRunning" → "isPaused" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isIdel" → "isPaused" → "isRunning" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isMapping" → "Error" → "isMapping" → "Error" → "isMapping" → "Error" → "isMapping" → "isDocked"` | 1 |
| `"isDocked" → "isMapping" → "Error" → "isMapping" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isDocking" → "Error" → "Self-Checking" → "isIdel" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isDocking" → "isRunning" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isIdel" → "isDocking" → "isPaused" → "isIdel" → "isMapping" → "isIdel" → "isRunning" → "isIdel" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isLifted" → "isIdel" → "isLifted" → "isIdel" → "isLifted" → "isIdel" → "isLifted" → "isIdel" → "isLifted" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isLifted" → "isRunning" → "isLifted" → "isRunning" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isLifted" → "isRunning" → "isLifted" → "isRunning" → "isLifted" → "isRunning" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isPaused" → "isLifted" → "isIdel" → "isLifted" → "isIdel" → "isRunning" → "isDocking" → "isDocked"` | 1 |

- Immer als Zwischenzustand: —
- Manchmal als Zwischenzustand: `"Error"`, `"Self-Checking"`, `"inSoftwareUpdate"`, `"isDocking"`, `"isIdel"`, `"isLifted"`, `"isMapping"`, `"isPaused"`, `"isRunning"`
- Nie als Zwischenzustand in vollständigen Folgen: —

## Boundary-Aufenthalte

Dauer und Progressdifferenz reichen von der ersten Beobachtung einer Boundary bis zum
nächsten beobachteten Boundarywechsel. Einheiten werden nicht angenommen.

| Boundary | Aufenthalte | Median Dauer | Median Progress-Δ | Ende | Unvollständig |
|---|---:|---:|---:|---|---:|
| `0` | 50 | 85.281 s | 181.000 | 1 (20), 14 (7), 58 (6), 12 (5), 24 (4), 28 (3), 17 (2), 2 (2), 26 (1) | 0 |
| `1` | 29 | 2189.905 s | -71.000 | 58 (20), 0 (9) | 0 |
| `12` | 12 | 5623.012 s | 1.500 | 14 (3), 18 (3), 0 (2), 27 (2), 17 (1), 28 (1) | 0 |
| `13` | 28 | 80517.340 s | -137.000 | 0 (19), 1 (9) | 1 |
| `14` | 77 | 1659.917 s | -81.000 | 13 (29), 2 (25), 18 (13), 28 (5), 12 (2), 17 (2), 27 (1) | 0 |
| `17` | 26 | 1604.222 s | -2.500 | 14 (21), 18 (3), 27 (1), 28 (1) | 0 |
| `18` | 26 | 1091.970 s | -91.500 | 17 (13), 0 (4), 2 (4), 14 (2), 28 (2), 26 (1) | 0 |
| `2` | 34 | 7639.194 s | 0.000 | 28 (17), 0 (7), 14 (3), 27 (3), 12 (2), 18 (2) | 0 |
| `24` | 29 | 949.994 s | 26.000 | 14 (29) | 0 |
| `26` | 28 | 1040.111 s | 5548.500 | 17 (6), 14 (5), 28 (5), 18 (4), 2 (3), 12 (2), 27 (2), 0 (1) | 0 |
| `27` | 9 | 349.696 s | 0.000 | 14 (4), 17 (2), 0 (1), 12 (1), 18 (1) | 0 |
| `28` | 33 | 8396.782 s | 0.000 | 26 (26), 0 (5), 14 (2) | 1 |
| `58` | 26 | 994.682 s | 57.000 | 24 (25), 0 (1) | 0 |

## Actions vor und nach Boundarywechseln

Berücksichtigt wird die zeitlich nächste Action-Beobachtung innerhalb von drei Sekunden;
ein Wert mit exakt gleichem Recorderzeitpunkt gilt als gleichzeitig.

| Boundarywechsel | Davor | Gleichzeitig | Danach | Häufigkeit |
|---|---|---|---|---:|
| `0`→`1` | — | `5` | — | 1 |
| `0`→`1` | — | `8` | `8` | 2 |
| `0`→`1` | — | `8` | — | 17 |
| `0`→`12` | — | `5` | — | 1 |
| `0`→`12` | — | `8` | — | 4 |
| `0`→`14` | — | `-1` | — | 6 |
| `0`→`14` | — | `8` | — | 1 |
| `0`→`17` | — | `8` | — | 2 |
| `0`→`2` | — | `5` | — | 2 |
| `0`→`24` | — | `8` | — | 4 |
| `0`→`26` | — | `5` | `-1` | 1 |
| `0`→`28` | — | `5` | — | 1 |
| `0`→`28` | — | `8` | — | 2 |
| `0`→`58` | — | `5` | — | 1 |
| `0`→`58` | — | `8` | — | 5 |
| `12`→`0` | — | `-1` | — | 1 |
| `12`→`0` | — | `5` | — | 1 |
| `12`→`14` | — | `-1` | — | 3 |
| `12`→`17` | `5` | `-1` | — | 1 |
| `12`→`18` | — | `-1` | — | 1 |
| `12`→`18` | — | `5` | — | 1 |
| `12`→`18` | — | `8` | — | 1 |
| `12`→`27` | — | `-1` | — | 2 |
| `12`→`28` | — | `8` | — | 1 |
| `13`→`0` | — | `-1` | — | 19 |
| `13`→`1` | — | `8` | — | 9 |
| `14`→`12` | — | `-1` | — | 1 |
| `14`→`12` | — | `8` | — | 1 |
| `14`→`13` | — | `-1` | — | 1 |
| `14`→`13` | — | `8` | — | 28 |
| `14`→`17` | — | `8` | — | 2 |
| `14`→`18` | — | `-1` | — | 1 |
| `14`→`18` | — | `8` | — | 12 |
| `14`→`2` | `5` | `-1` | — | 1 |
| `14`→`2` | — | `-1` | — | 20 |
| `14`→`2` | — | `5` | — | 3 |
| `14`→`2` | — | `8` | — | 1 |
| `14`→`27` | — | `8` | — | 1 |
| `14`→`28` | `5` | `-1` | — | 2 |
| `14`→`28` | — | `-1` | — | 2 |
| `14`→`28` | — | `8` | — | 1 |
| `17`→`14` | `5` | `-1` | — | 4 |
| `17`→`14` | — | `-1` | — | 16 |
| `17`→`14` | — | `8` | — | 1 |
| `17`→`18` | — | `-1` | — | 2 |
| `17`→`18` | — | `5` | — | 1 |
| `17`→`27` | — | `-1` | — | 1 |
| `17`→`28` | — | `8` | — | 1 |
| `18`→`0` | — | `-1` | — | 1 |
| `18`→`0` | — | `5` | — | 2 |
| `18`→`0` | — | `8` | — | 1 |
| `18`→`14` | — | `-1` | — | 2 |
| `18`→`17` | `5` | `-1` | — | 4 |
| `18`→`17` | `5` | `5` | — | 1 |
| `18`→`17` | — | `-1` | — | 6 |
| `18`→`17` | — | `8` | — | 2 |
| `18`→`2` | — | `-1` | — | 4 |
| `18`→`26` | — | `8` | — | 1 |
| `18`→`28` | `5` | `5` | — | 1 |
| `18`→`28` | — | `-1` | — | 1 |
| `1`→`0` | — | `-1` | `-1` | 1 |
| `1`→`0` | — | `-1` | — | 8 |
| `1`→`58` | — | `-1` | — | 1 |
| `1`→`58` | — | `8` | `8` | 1 |
| `1`→`58` | — | `8` | — | 18 |
| `24`→`14` | — | `8` | — | 29 |
| `26`→`0` | — | `5` | — | 1 |
| `26`→`12` | `5` | `-1` | — | 2 |
| `26`→`14` | — | `-1` | — | 5 |
| `26`→`17` | — | `-1` | — | 4 |
| `26`→`17` | — | `5` | — | 2 |
| `26`→`18` | — | `-1` | — | 2 |
| `26`→`18` | — | `5` | — | 1 |
| `26`→`18` | — | `8` | — | 1 |
| `26`→`2` | — | `-1` | — | 3 |
| `26`→`27` | `5` | `-1` | — | 1 |
| `26`→`27` | — | `-1` | — | 1 |
| `26`→`28` | — | `-1` | — | 4 |
| `26`→`28` | — | `5` | — | 1 |
| `27`→`0` | `-1` | `5` | — | 1 |
| `27`→`12` | — | `5` | — | 1 |
| `27`→`14` | `5` | `-1` | — | 1 |
| `27`→`14` | — | `-1` | — | 3 |
| `27`→`17` | — | `-1` | — | 1 |
| `27`→`17` | — | `5` | — | 1 |
| `27`→`18` | `5` | `-1` | — | 1 |
| `28`→`0` | — | `-1` | — | 4 |
| `28`→`0` | — | `5` | — | 1 |
| `28`→`14` | — | `-1` | — | 1 |
| `28`→`14` | — | `8` | — | 1 |
| `28`→`26` | `5` | `-1` | — | 6 |
| `28`→`26` | `5` | `5` | — | 1 |
| `28`→`26` | — | `-1` | — | 16 |
| `28`→`26` | — | `5` | — | 1 |
| `28`→`26` | — | `8` | — | 2 |
| `2`→`0` | `5` | `5` | — | 1 |
| `2`→`0` | — | `-1` | — | 3 |
| `2`→`0` | — | `5` | — | 3 |
| `2`→`12` | `5` | `-1` | — | 1 |
| `2`→`12` | — | `-1` | — | 1 |
| `2`→`14` | — | `-1` | — | 3 |
| `2`→`18` | — | `-1` | — | 2 |
| `2`→`27` | — | `-1` | — | 2 |
| `2`→`27` | — | `8` | — | 1 |
| `2`→`28` | `5` | `-1` | — | 3 |
| `2`→`28` | — | `-1` | — | 12 |
| `2`→`28` | — | `5` | — | 1 |
| `2`→`28` | — | `8` | — | 1 |
| `58`→`0` | — | `-1` | — | 1 |
| `58`→`24` | — | `8` | — | 25 |

## Byteanalyse `mapWorkPosition`

Gültige 128-Hexzeichen-Werte: 25960/25960. Bytepositionen sind nullbasiert. Die
Analyse beschreibt nur Änderungen; sie interpretiert das Format nicht. Eine Position
ist konstant bei 0 Wechseln, selten geändert bei einer Rate unter 0,1, sonst häufig.

| Byte | Vergleiche | Änderungen | Änderungsrate | Einordnung |
|---:|---:|---:|---:|---|
| 0 | 25958 | 11144 | 0.429 | häufig geändert |
| 1 | 25958 | 11144 | 0.429 | häufig geändert |
| 2 | 25958 | 11144 | 0.429 | häufig geändert |
| 3 | 25958 | 11386 | 0.439 | häufig geändert |
| 4 | 25958 | 0 | 0.000 | konstant |
| 5 | 25958 | 0 | 0.000 | konstant |
| 6 | 25958 | 0 | 0.000 | konstant |
| 7 | 25958 | 798 | 0.031 | selten geändert |
| 8 | 25958 | 0 | 0.000 | konstant |
| 9 | 25958 | 0 | 0.000 | konstant |
| 10 | 25958 | 0 | 0.000 | konstant |
| 11 | 25958 | 17 | 0.001 | selten geändert |
| 12 | 25958 | 0 | 0.000 | konstant |
| 13 | 25958 | 0 | 0.000 | konstant |
| 14 | 25958 | 0 | 0.000 | konstant |
| 15 | 25958 | 407 | 0.016 | selten geändert |
| 16 | 25958 | 0 | 0.000 | konstant |
| 17 | 25958 | 0 | 0.000 | konstant |
| 18 | 25958 | 11947 | 0.460 | häufig geändert |
| 19 | 25958 | 25912 | 0.998 | häufig geändert |
| 20 | 25958 | 0 | 0.000 | konstant |
| 21 | 25958 | 0 | 0.000 | konstant |
| 22 | 25958 | 0 | 0.000 | konstant |
| 23 | 25958 | 0 | 0.000 | konstant |
| 24 | 25958 | 0 | 0.000 | konstant |
| 25 | 25958 | 0 | 0.000 | konstant |
| 26 | 25958 | 0 | 0.000 | konstant |
| 27 | 25958 | 0 | 0.000 | konstant |
| 28 | 25958 | 0 | 0.000 | konstant |
| 29 | 25958 | 0 | 0.000 | konstant |
| 30 | 25958 | 0 | 0.000 | konstant |
| 31 | 25958 | 0 | 0.000 | konstant |
| 32 | 25958 | 0 | 0.000 | konstant |
| 33 | 25958 | 0 | 0.000 | konstant |
| 34 | 25958 | 0 | 0.000 | konstant |
| 35 | 25958 | 0 | 0.000 | konstant |
| 36 | 25958 | 0 | 0.000 | konstant |
| 37 | 25958 | 0 | 0.000 | konstant |
| 38 | 25958 | 0 | 0.000 | konstant |
| 39 | 25958 | 0 | 0.000 | konstant |
| 40 | 25958 | 0 | 0.000 | konstant |
| 41 | 25958 | 0 | 0.000 | konstant |
| 42 | 25958 | 0 | 0.000 | konstant |
| 43 | 25958 | 0 | 0.000 | konstant |
| 44 | 25958 | 0 | 0.000 | konstant |
| 45 | 25958 | 0 | 0.000 | konstant |
| 46 | 25958 | 0 | 0.000 | konstant |
| 47 | 25958 | 0 | 0.000 | konstant |
| 48 | 25958 | 0 | 0.000 | konstant |
| 49 | 25958 | 0 | 0.000 | konstant |
| 50 | 25958 | 0 | 0.000 | konstant |
| 51 | 25958 | 0 | 0.000 | konstant |
| 52 | 25958 | 0 | 0.000 | konstant |
| 53 | 25958 | 0 | 0.000 | konstant |
| 54 | 25958 | 0 | 0.000 | konstant |
| 55 | 25958 | 0 | 0.000 | konstant |
| 56 | 25958 | 0 | 0.000 | konstant |
| 57 | 25958 | 0 | 0.000 | konstant |
| 58 | 25958 | 0 | 0.000 | konstant |
| 59 | 25958 | 0 | 0.000 | konstant |
| 60 | 25958 | 0 | 0.000 | konstant |
| 61 | 25958 | 0 | 0.000 | konstant |
| 62 | 25958 | 0 | 0.000 | konstant |
| 63 | 25958 | 0 | 0.000 | konstant |
