# Discovery: Sequenzen

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-08-09T17:28:29.938000Z`
- Analysierte Dateien: 20752
- Zeitraum: 2026-08-07T07:59:21.728000Z bis 2026-08-09T17:28:29.938000Z
- Geräte: 2
- Analyzer-Version: `0.1.0`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Übergangsmatrizen enthalten alle aufeinanderfolgenden Beobachtungen einschließlich
Wiederholungen. Sequenzen der Länge 2-4 werden pro Gerät nach dem Entfernen nur
unmittelbar gleicher Nachbarwerte gebildet. Es werden keine Zustände interpretiert.

## `state.state`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `"Self-Checking"` | `"Self-Checking"` | 3 | 0.600 | 21.102 s |
| `"Self-Checking"` | `"isDocked"` | 2 | 0.400 | 1637.633 s |
| `"isDocked"` | `"Self-Checking"` | 2 | 0.003 | 730.210 s |
| `"isDocked"` | `"isDocked"` | 557 | 0.938 | 613.712 s |
| `"isDocked"` | `"isDocking"` | 1 | 0.002 | 4639.099 s |
| `"isDocked"` | `"isIdel"` | 14 | 0.024 | 1.356 s |
| `"isDocked"` | `"isRunning"` | 20 | 0.034 | 303.304 s |
| `"isDocking"` | `"isDocked"` | 21 | 0.304 | 44.101 s |
| `"isDocking"` | `"isDocking"` | 42 | 0.609 | 24.004 s |
| `"isDocking"` | `"isPaused"` | 5 | 0.072 | 15.079 s |
| `"isDocking"` | `"isRunning"` | 1 | 0.014 | 194.428 s |
| `"isIdel"` | `"isDocked"` | 14 | 0.318 | 0.404 s |
| `"isIdel"` | `"isDocking"` | 2 | 0.045 | 148.739 s |
| `"isIdel"` | `"isIdel"` | 23 | 0.523 | 21.368 s |
| `"isIdel"` | `"isRunning"` | 5 | 0.114 | 40.469 s |
| `"isLifted"` | `"isRunning"` | 1 | 1.000 | 4.098 s |
| `"isPaused"` | `"isDocked"` | 1 | 0.036 | 306.477 s |
| `"isPaused"` | `"isDocking"` | 7 | 0.250 | 65.454 s |
| `"isPaused"` | `"isPaused"` | 17 | 0.607 | 28.666 s |
| `"isPaused"` | `"isRunning"` | 3 | 0.107 | 29.774 s |
| `"isRunning"` | `"isDocking"` | 17 | 0.030 | 84.990 s |
| `"isRunning"` | `"isIdel"` | 7 | 0.012 | 30.627 s |
| `"isRunning"` | `"isLifted"` | 1 | 0.002 | 5.244 s |
| `"isRunning"` | `"isPaused"` | 6 | 0.011 | 37.611 s |
| `"isRunning"` | `"isRunning"` | 534 | 0.945 | 84.061 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `"isDocking" → "isDocked"` | 21 |
| `"isDocked" → "isRunning"` | 20 |
| `"isRunning" → "isDocking"` | 17 |
| `"isDocked" → "isIdel"` | 14 |
| `"isIdel" → "isDocked"` | 14 |
| `"isPaused" → "isDocking"` | 7 |
| `"isRunning" → "isIdel"` | 7 |
| `"isRunning" → "isPaused"` | 6 |
| `"isDocking" → "isPaused"` | 5 |
| `"isIdel" → "isRunning"` | 5 |
| `"isPaused" → "isRunning"` | 3 |
| `"Self-Checking" → "isDocked"` | 2 |
| `"isDocked" → "Self-Checking"` | 2 |
| `"isIdel" → "isDocking"` | 2 |
| `"isDocked" → "isDocking"` | 1 |
| `"isDocking" → "isRunning"` | 1 |
| `"isLifted" → "isRunning"` | 1 |
| `"isPaused" → "isDocked"` | 1 |
| `"isRunning" → "isLifted"` | 1 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `"isRunning" → "isDocking" → "isDocked"` | 16 |
| `"isDocked" → "isIdel" → "isDocked"` | 14 |
| `"isDocking" → "isDocked" → "isIdel"` | 14 |
| `"isDocked" → "isRunning" → "isDocking"` | 13 |
| `"isIdel" → "isDocked" → "isRunning"` | 13 |
| `"isIdel" → "isRunning" → "isIdel"` | 5 |
| `"isPaused" → "isDocking" → "isPaused"` | 5 |
| `"isRunning" → "isIdel" → "isRunning"` | 5 |
| `"isDocked" → "isRunning" → "isPaused"` | 4 |
| `"isDocking" → "isDocked" → "isRunning"` | 4 |
| `"isDocking" → "isPaused" → "isDocking"` | 4 |
| `"isRunning" → "isPaused" → "isDocking"` | 3 |
| `"isDocked" → "Self-Checking" → "isDocked"` | 2 |
| `"isDocked" → "isRunning" → "isIdel"` | 2 |
| `"isIdel" → "isDocking" → "isDocked"` | 2 |
| `"isPaused" → "isDocking" → "isDocked"` | 2 |
| `"isPaused" → "isRunning" → "isPaused"` | 2 |
| `"isRunning" → "isIdel" → "isDocking"` | 2 |
| `"isRunning" → "isPaused" → "isRunning"` | 2 |
| `"Self-Checking" → "isDocked" → "Self-Checking"` | 1 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `"isDocking" → "isDocked" → "isIdel" → "isDocked"` | 14 |
| `"isDocked" → "isIdel" → "isDocked" → "isRunning"` | 13 |
| `"isDocked" → "isRunning" → "isDocking" → "isDocked"` | 12 |
| `"isRunning" → "isDocking" → "isDocked" → "isIdel"` | 11 |
| `"isIdel" → "isDocked" → "isRunning" → "isDocking"` | 10 |
| `"isRunning" → "isIdel" → "isRunning" → "isIdel"` | 5 |
| `"isPaused" → "isDocking" → "isPaused" → "isDocking"` | 4 |
| `"isDocking" → "isPaused" → "isDocking" → "isPaused"` | 3 |
| `"isIdel" → "isRunning" → "isIdel" → "isRunning"` | 3 |
| `"isRunning" → "isDocking" → "isDocked" → "isRunning"` | 3 |
| `"isDocked" → "isRunning" → "isIdel" → "isRunning"` | 2 |
| `"isDocked" → "isRunning" → "isPaused" → "isDocking"` | 2 |
| `"isIdel" → "isDocked" → "isRunning" → "isPaused"` | 2 |
| `"isIdel" → "isRunning" → "isIdel" → "isDocking"` | 2 |
| `"isPaused" → "isDocking" → "isDocked" → "isIdel"` | 2 |
| `"isRunning" → "isIdel" → "isDocking" → "isDocked"` | 2 |
| `"isRunning" → "isPaused" → "isDocking" → "isPaused"` | 2 |
| `"Self-Checking" → "isDocked" → "Self-Checking" → "isDocked"` | 1 |
| `"Self-Checking" → "isDocked" → "isRunning" → "isDocking"` | 1 |
| `"isDocked" → "Self-Checking" → "isDocked" → "Self-Checking"` | 1 |

## `location.vehicleState`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `1` | `1` | 707 | 0.985 | 435.722 s |
| `1` | `4` | 11 | 0.015 | 231.694 s |
| `2` | `1` | 12 | 0.109 | 277.257 s |
| `2` | `2` | 80 | 0.727 | 291.000 s |
| `2` | `3` | 12 | 0.109 | 2.720 s |
| `2` | `4` | 4 | 0.036 | 103.076 s |
| `2` | `5` | 2 | 0.018 | 69.044 s |
| `3` | `2` | 12 | 0.057 | 0.637 s |
| `3` | `3` | 182 | 0.871 | 5.262 s |
| `3` | `4` | 1 | 0.005 | 1.032 s |
| `3` | `5` | 14 | 0.067 | 71.680 s |
| `4` | `3` | 3 | 0.000 | 1.299 s |
| `4` | `4` | 15381 | 0.999 | 2.031 s |
| `4` | `5` | 15 | 0.001 | 1.900 s |
| `5` | `2` | 18 | 0.020 | 32.741 s |
| `5` | `3` | 11 | 0.012 | 17.418 s |
| `5` | `4` | 1 | 0.001 | 155.561 s |
| `5` | `5` | 864 | 0.962 | 2.038 s |
| `5` | `6` | 4 | 0.004 | 8.148 s |
| `6` | `3` | 1 | 0.091 | 31.292 s |
| `6` | `5` | 3 | 0.273 | 2.150 s |
| `6` | `6` | 7 | 0.636 | 26.115 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `5 → 2` | 18 |
| `4 → 5` | 15 |
| `3 → 5` | 14 |
| `2 → 1` | 12 |
| `2 → 3` | 12 |
| `3 → 2` | 12 |
| `1 → 4` | 11 |
| `5 → 3` | 11 |
| `2 → 4` | 4 |
| `5 → 6` | 4 |
| `4 → 3` | 3 |
| `6 → 5` | 3 |
| `2 → 5` | 2 |
| `3 → 4` | 1 |
| `5 → 4` | 1 |
| `6 → 3` | 1 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `4 → 5 → 2` | 14 |
| `2 → 3 → 2` | 12 |
| `5 → 2 → 3` | 12 |
| `2 → 1 → 4` | 10 |
| `5 → 3 → 5` | 10 |
| `1 → 4 → 5` | 9 |
| `3 → 2 → 1` | 8 |
| `3 → 5 → 3` | 8 |
| `2 → 4 → 5` | 4 |
| `3 → 5 → 2` | 4 |
| `5 → 2 → 1` | 4 |
| `3 → 2 → 4` | 3 |
| `4 → 3 → 5` | 3 |
| `5 → 6 → 5` | 3 |
| `6 → 5 → 3` | 3 |
| `1 → 4 → 3` | 2 |
| `2 → 5 → 6` | 2 |
| `3 → 5 → 6` | 2 |
| `3 → 2 → 5` | 1 |
| `3 → 4 → 3` | 1 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `5 → 2 → 3 → 2` | 12 |
| `4 → 5 → 2 → 3` | 10 |
| `1 → 4 → 5 → 2` | 9 |
| `2 → 1 → 4 → 5` | 8 |
| `2 → 3 → 2 → 1` | 8 |
| `3 → 2 → 1 → 4` | 7 |
| `3 → 5 → 3 → 5` | 7 |
| `5 → 3 → 5 → 3` | 6 |
| `2 → 4 → 5 → 2` | 4 |
| `2 → 3 → 2 → 4` | 3 |
| `3 → 2 → 4 → 5` | 3 |
| `4 → 5 → 2 → 1` | 3 |
| `5 → 2 → 1 → 4` | 3 |
| `5 → 3 → 5 → 2` | 3 |
| `5 → 6 → 5 → 3` | 3 |
| `6 → 5 → 3 → 5` | 3 |
| `1 → 4 → 3 → 5` | 2 |
| `2 → 1 → 4 → 3` | 2 |
| `3 → 5 → 2 → 3` | 2 |
| `3 → 5 → 6 → 5` | 2 |

## `location.type`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `1` | `1` | 15356 | 0.885 | 12.170 s |
| `1` | `2` | 1334 | 0.077 | 1.502 s |
| `1` | `3` | 614 | 0.035 | 7.156 s |
| `1` | `4` | 42 | 0.002 | 24.433 s |
| `2` | `1` | 1339 | 0.987 | 0.814 s |
| `2` | `2` | 10 | 0.007 | 0.205 s |
| `2` | `3` | 5 | 0.004 | 0.916 s |
| `2` | `4` | 3 | 0.002 | 0.104 s |
| `3` | `1` | 610 | 0.908 | 287.403 s |
| `3` | `2` | 10 | 0.015 | 14.588 s |
| `3` | `3` | 36 | 0.054 | 27.352 s |
| `3` | `4` | 16 | 0.024 | 83.788 s |
| `4` | `1` | 41 | 0.612 | 15.909 s |
| `4` | `2` | 3 | 0.045 | 10.374 s |
| `4` | `3` | 18 | 0.269 | 4.773 s |
| `4` | `4` | 5 | 0.075 | 5.984 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `2 → 1` | 1339 |
| `1 → 2` | 1334 |
| `1 → 3` | 614 |
| `3 → 1` | 610 |
| `1 → 4` | 42 |
| `4 → 1` | 41 |
| `4 → 3` | 18 |
| `3 → 4` | 16 |
| `3 → 2` | 10 |
| `2 → 3` | 5 |
| `2 → 4` | 3 |
| `4 → 2` | 3 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `1 → 2 → 1` | 1326 |
| `2 → 1 → 2` | 1232 |
| `1 → 3 → 1` | 590 |
| `3 → 1 → 3` | 493 |
| `2 → 1 → 3` | 96 |
| `3 → 1 → 2` | 95 |
| `1 → 4 → 1` | 31 |
| `4 → 1 → 3` | 24 |
| `3 → 1 → 4` | 21 |
| `4 → 3 → 1` | 15 |
| `1 → 3 → 4` | 14 |
| `2 → 1 → 4` | 11 |
| `3 → 2 → 1` | 10 |
| `4 → 1 → 4` | 10 |
| `1 → 3 → 2` | 9 |
| `1 → 4 → 3` | 8 |
| `3 → 4 → 1` | 8 |
| `3 → 4 → 3` | 8 |
| `4 → 1 → 2` | 7 |
| `1 → 2 → 3` | 5 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `2 → 1 → 2 → 1` | 1225 |
| `1 → 2 → 1 → 2` | 1223 |
| `1 → 3 → 1 → 3` | 486 |
| `3 → 1 → 3 → 1` | 479 |
| `3 → 1 → 2 → 1` | 94 |
| `1 → 2 → 1 → 3` | 93 |
| `1 → 3 → 1 → 2` | 90 |
| `2 → 1 → 3 → 1` | 87 |
| `4 → 1 → 3 → 1` | 23 |
| `1 → 4 → 1 → 3` | 20 |
| `3 → 1 → 4 → 1` | 14 |
| `1 → 3 → 1 → 4` | 13 |
| `3 → 1 → 3 → 4` | 13 |
| `1 → 2 → 1 → 4` | 10 |
| `1 → 3 → 2 → 1` | 9 |
| `2 → 1 → 4 → 1` | 9 |
| `1 → 3 → 4 → 3` | 8 |
| `2 → 1 → 3 → 2` | 8 |
| `3 → 2 → 1 → 2` | 8 |
| `4 → 1 → 4 → 1` | 8 |

## `location.action`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `-1` | `-1` | 269 | 0.494 | 443.758 s |
| `-1` | `5` | 259 | 0.475 | 72.683 s |
| `-1` | `8` | 17 | 0.031 | 98.456 s |
| `5` | `-1` | 259 | 0.463 | 330.251 s |
| `5` | `5` | 299 | 0.534 | 29.313 s |
| `5` | `8` | 2 | 0.004 | 38.382 s |
| `8` | `-1` | 17 | 0.068 | 17.254 s |
| `8` | `5` | 3 | 0.012 | 18.357 s |
| `8` | `8` | 230 | 0.920 | 16.491 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `-1 → 5` | 259 |
| `5 → -1` | 259 |
| `-1 → 8` | 17 |
| `8 → -1` | 17 |
| `8 → 5` | 3 |
| `5 → 8` | 2 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `-1 → 5 → -1` | 257 |
| `5 → -1 → 5` | 242 |
| `8 → -1 → 5` | 17 |
| `5 → -1 → 8` | 16 |
| `-1 → 8 → -1` | 14 |
| `-1 → 8 → 5` | 3 |
| `-1 → 5 → 8` | 2 |
| `5 → 8 → -1` | 2 |
| `8 → 5 → -1` | 2 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `-1 → 5 → -1 → 5` | 240 |
| `5 → -1 → 5 → -1` | 240 |
| `8 → -1 → 5 → -1` | 17 |
| `-1 → 5 → -1 → 8` | 16 |
| `-1 → 8 → -1 → 5` | 14 |
| `5 → -1 → 8 → -1` | 13 |
| `5 → -1 → 8 → 5` | 3 |
| `-1 → 5 → 8 → -1` | 2 |
| `-1 → 8 → 5 → -1` | 2 |
| `5 → -1 → 5 → 8` | 2 |
| `5 → 8 → -1 → 5` | 2 |
| `8 → 5 → -1 → 5` | 2 |

## `location.subAction`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `6` | `6` | 248 | 1.000 | 953.294 s |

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
| `0` | `24` | 2 | 1.000 | 114.178 s |
| `1` | `0` | 1 | 0.005 | 80316.794 s |
| `1` | `1` | 191 | 0.995 | 19.506 s |
| `12` | `12` | 98 | 0.990 | 35.162 s |
| `12` | `18` | 1 | 0.010 | 184.063 s |
| `13` | `1` | 2 | 0.012 | 50.344 s |
| `13` | `13` | 161 | 0.988 | 18.200 s |
| `14` | `13` | 2 | 0.007 | 49.951 s |
| `14` | `14` | 277 | 0.975 | 144.638 s |
| `14` | `17` | 2 | 0.007 | 10688.111 s |
| `14` | `2` | 1 | 0.004 | 40.962 s |
| `14` | `27` | 2 | 0.007 | 78.553 s |
| `17` | `12` | 1 | 0.010 | 171.014 s |
| `17` | `14` | 1 | 0.010 | 510.920 s |
| `17` | `17` | 94 | 0.969 | 17.660 s |
| `17` | `27` | 1 | 0.010 | 410.284 s |
| `18` | `18` | 74 | 0.987 | 12.972 s |
| `18` | `28` | 1 | 0.013 | 20.044 s |
| `2` | `17` | 1 | 0.010 | 130.056 s |
| `2` | `2` | 99 | 0.990 | 37.171 s |
| `24` | `14` | 2 | 0.014 | 145.220 s |
| `24` | `24` | 141 | 0.986 | 11.915 s |
| `26` | `26` | 55 | 0.982 | 10.129 s |
| `26` | `28` | 1 | 0.018 | 380.720 s |
| `27` | `14` | 3 | 0.071 | 1412.793 s |
| `27` | `27` | 39 | 0.929 | 9.155 s |
| `28` | `14` | 1 | 0.010 | 58309.718 s |
| `28` | `26` | 1 | 0.010 | 60.948 s |
| `28` | `28` | 100 | 0.980 | 123.002 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `27 → 14` | 3 |
| `0 → 24` | 2 |
| `13 → 1` | 2 |
| `14 → 13` | 2 |
| `14 → 17` | 2 |
| `14 → 27` | 2 |
| `24 → 14` | 2 |
| `1 → 0` | 1 |
| `12 → 18` | 1 |
| `14 → 2` | 1 |
| `17 → 12` | 1 |
| `17 → 14` | 1 |
| `17 → 27` | 1 |
| `18 → 28` | 1 |
| `2 → 17` | 1 |
| `26 → 28` | 1 |
| `28 → 14` | 1 |
| `28 → 26` | 1 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| `0 → 24 → 14` | 2 |
| `14 → 13 → 1` | 2 |
| `14 → 27 → 14` | 2 |
| `24 → 14 → 13` | 2 |
| `1 → 0 → 24` | 1 |
| `12 → 18 → 28` | 1 |
| `13 → 1 → 0` | 1 |
| `14 → 17 → 12` | 1 |
| `14 → 17 → 14` | 1 |
| `14 → 2 → 17` | 1 |
| `17 → 12 → 18` | 1 |
| `17 → 14 → 27` | 1 |
| `17 → 27 → 14` | 1 |
| `18 → 28 → 26` | 1 |
| `2 → 17 → 27` | 1 |
| `26 → 28 → 14` | 1 |
| `27 → 14 → 17` | 1 |
| `27 → 14 → 2` | 1 |
| `28 → 14 → 27` | 1 |
| `28 → 26 → 28` | 1 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| `0 → 24 → 14 → 13` | 2 |
| `24 → 14 → 13 → 1` | 2 |
| `1 → 0 → 24 → 14` | 1 |
| `12 → 18 → 28 → 26` | 1 |
| `13 → 1 → 0 → 24` | 1 |
| `14 → 13 → 1 → 0` | 1 |
| `14 → 17 → 12 → 18` | 1 |
| `14 → 17 → 14 → 27` | 1 |
| `14 → 2 → 17 → 27` | 1 |
| `14 → 27 → 14 → 2` | 1 |
| `17 → 12 → 18 → 28` | 1 |
| `17 → 14 → 27 → 14` | 1 |
| `17 → 27 → 14 → 17` | 1 |
| `18 → 28 → 26 → 28` | 1 |
| `2 → 17 → 27 → 14` | 1 |
| `26 → 28 → 14 → 27` | 1 |
| `27 → 14 → 17 → 12` | 1 |
| `27 → 14 → 2 → 17` | 1 |
| `28 → 14 → 27 → 14` | 1 |
| `28 → 26 → 28 → 14` | 1 |

## `location.partitionIds`

### Übergangsmatrix

| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |
|---|---|---:|---:|---:|
| `[1,13,14,24]` | `[1,13,14,24]` | 39 | 1.000 | 2363.546 s |
| `[14]` | `[14]` | 16 | 0.941 | 1725.481 s |
| `[14]` | `[26,28]` | 1 | 0.059 | 55449.688 s |
| `[26,28]` | `[26,28]` | 11 | 1.000 | 301.360 s |

### Häufige Sequenzen - Länge 2

| Folge | Häufigkeit |
|---|---:|
| `[14] → [26,28]` | 1 |

### Häufige Sequenzen - Länge 3

| Folge | Häufigkeit |
|---|---:|
| — | 0 |

### Häufige Sequenzen - Länge 4

| Folge | Häufigkeit |
|---|---:|
| — | 0 |

## Gleichzeitige Änderungen bei Boundarywechseln

Fenster: ±3 Sekunden; die Tabelle zeigt zeitliche Nähe, keine Ursache.

| Zeitpunkt | Boundary | Weitere beobachtete Wechsel |
|---|---|---|
| 2026-08-07T19:27:03.450000Z | `14`→`17` | `location.action` 5→-1; `location.currentMowProgress` 4820→234; `location.mowingPercentage` 48→2; `location.subtotalArea` "43.0"→"0.84"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-07T19:36:22.463000Z | `17`→`14` | `location.currentMowProgress` 462→3330; `location.mowingPercentage` 4→33; `location.subtotalArea` "1.65"→"22.97"; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-08T05:02:33.753000Z | `14`→`27` | `location.currentMowProgress` 5641→7406; `location.subtotalArea` "57.04"→"57.28"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T05:06:26.793000Z | `27`→`14` | `location.action` -1→5; `location.currentMowProgress` 10000→5707; `location.subtotalArea` "59.05"→"59.65"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T05:29:56.747000Z | `14`→`2` | `location.action` -1→8; `location.currentMowProgress` 10000→152; `location.subtotalArea` "98.02"→"99.53"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T06:33:26.746000Z | `2`→`17` | `location.action` -1→8; `location.currentMowProgress` 10000→427; `location.subtotalArea` "199.3"→"199.75"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T07:01:06.912000Z | `17`→`27` | `location.action` 5→-1; `location.currentMowProgress` 7912→7355; `location.mowingPercentage` 44→10; `location.subtotalArea` "238.73"→"57.04"; `location.type` 3→2 |
| 2026-08-08T08:10:00.217000Z | `27`→`14` | `location.action` -1→5; `location.currentMowProgress` 7355→10000; `location.mowingPercentage` 10→44; `location.subtotalArea` "57.04"→"238.8"; `location.type` 1→4; `location.type` 3→4; `location.type` 4→1; `location.type` 4→2; `location.vehicleState` 2→4 |
| 2026-08-08T08:11:52.507000Z | `14`→`17` | `location.action` 5→-1; `location.currentMowProgress` 10000→8011; `location.subtotalArea` "238.8"→"239.25"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T08:20:45.591000Z | `17`→`12` | `location.action` -1→8; `location.currentMowProgress` 10000→160; `location.subtotalArea` "249.59"→"251.2"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T09:21:15.535000Z | `12`→`18` | `location.action` -1→8; `location.currentMowProgress` 10000→249; `location.subtotalArea` "349.96"→"350.7"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T09:37:35.539000Z | `18`→`28` | `location.currentMowProgress` 9948→0; `location.subtotalArea` "379.45"→"379.58"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T13:03:36.656000Z | `28`→`26` | `location.action` -1→8; `location.currentMowProgress` 10000→233; `location.mowingPercentage` 89→90; `location.subtotalArea` "138.76"→"139.13"; `location.type` 1→2; `location.type` 1→3; `location.type` 2→1; `location.type` 3→1 |
| 2026-08-08T13:19:14.487000Z | `26`→`28` | `location.currentMowProgress` 10000→2632; `location.mowingPercentage` 100→23; `location.subtotalArea` "154.55"→"37.06"; `location.type` 1→2; `location.type` 2→3 |
| 2026-08-09T05:31:04.205000Z | `28`→`14` | `location.action` 5→-1; `location.currentMowProgress` 2632→10000; `location.mowingPercentage` 23→98; `location.subtotalArea` "37.06"→"527.32"; `location.type` 1→3; `location.type` 2→1; `location.type` 4→2 |
| 2026-08-09T05:32:24.230000Z | `14`→`27` | `location.action` -1→8; `location.currentMowProgress` 10000→332; `location.subtotalArea` "527.32"→"527.53"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-09T05:36:13.319000Z | `27`→`14` | `location.action` -1→5; `location.action` 5→-1; `location.currentMowProgress` 10000→0; `location.currentMowProgress` 9795→10000; `location.mowingPercentage` 99→100; `location.subtotalArea` "533.79"→"533.86"; `location.subtotalArea` "533.86"→"444.45"; `location.type` 1→2; `location.type` 1→2; `location.type` 2→1; `location.type` 2→1 |
| 2026-08-08T07:02:24.750000Z | `0`→`24` | `location.action` -1→8; `location.currentMowProgress` 0→145; `location.subtotalArea` "100.31"→"100.6"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T07:18:45.138000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→375; `location.mowingPercentage` 79→80; `location.subtotalArea` "93.67"→"94.59"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T07:44:14.827000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→199; `location.mowingPercentage` 72→73; `location.subtotalArea` "84.47"→"85.06"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-08T08:09:55.010000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→244; `location.mowingPercentage` 62→63; `location.subtotalArea` "73.8"→"74.87"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-09T07:00:14.737000Z | `1`→`0` | `location.currentMowProgress` 10000→0; `location.mowingPercentage` 100→85; `location.subtotalArea` "117.31"→"100.03"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-09T07:02:04.696000Z | `0`→`24` | `location.action` -1→8; `location.currentMowProgress` 0→105; `location.subtotalArea` "100.03"→"100.25"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-09T07:18:34.741000Z | `24`→`14` | `location.action` -1→8; `location.currentMowProgress` 10000→227; `location.subtotalArea` "93.89"→"94.44"; `location.type` 1→2 |
| 2026-08-09T07:43:14.759000Z | `14`→`13` | `location.action` -1→8; `location.currentMowProgress` 10000→250; `location.mowingPercentage` 72→73; `location.subtotalArea` "84.54"→"85.25"; `location.type` 1→2; `location.type` 2→1 |
| 2026-08-09T08:08:05.452000Z | `13`→`1` | `location.action` -1→8; `location.currentMowProgress` 10000→151; `location.subtotalArea` "73.78"→"74.44"; `location.type` 1→2; `location.type` 2→1 |

## Fahrtfolgen zwischen zwei `isDocked`-Beobachtungen

Eine Fahrtfolge ist hier rein formal eine komprimierte Folge von `isDocked` bis zum
nächsten `isDocked`. Unvollständige Folgen am Rand des Datenbestands fehlen.

| Folge | Häufigkeit |
|---|---:|
| `"isDocked" → "isIdel" → "isDocked"` | 14 |
| `"isDocked" → "isRunning" → "isDocking" → "isDocked"` | 12 |
| `"isDocked" → "Self-Checking" → "isDocked"` | 2 |
| `"isDocked" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isDocking" → "isRunning" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isIdel" → "isRunning" → "isIdel" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isIdel" → "isRunning" → "isIdel" → "isRunning" → "isIdel" → "isRunning" → "isIdel" → "isRunning" → "isIdel" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isLifted" → "isRunning" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isPaused" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isPaused" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isPaused" → "isDocking" → "isPaused" → "isDocking" → "isPaused" → "isDocking" → "isPaused" → "isRunning" → "isPaused" → "isDocking" → "isPaused" → "isDocking" → "isPaused" → "isDocking" → "isDocked"` | 1 |
| `"isDocked" → "isRunning" → "isPaused" → "isRunning" → "isPaused" → "isRunning" → "isDocking" → "isDocked"` | 1 |

- Immer als Zwischenzustand: —
- Manchmal als Zwischenzustand: `"Self-Checking"`, `"isDocking"`, `"isIdel"`, `"isLifted"`, `"isPaused"`, `"isRunning"`
- Nie als Zwischenzustand in vollständigen Folgen: —

## Boundary-Aufenthalte

Dauer und Progressdifferenz reichen von der ersten Beobachtung einer Boundary bis zum
nächsten beobachteten Boundarywechsel. Einheiten werden nicht angenommen.

| Boundary | Aufenthalte | Median Dauer | Median Progress-Δ | Ende | Unvollständig |
|---|---:|---:|---:|---|---:|
| `0` | 2 | 114.178 s | 125.000 | 24 (2) | 0 |
| `1` | 1 | 82219.727 s | -244.000 | 0 (1) | 1 |
| `12` | 1 | 3629.944 s | 89.000 | 18 (1) | 0 |
| `13` | 2 | 1515.438 s | -27.000 | 1 (2) | 0 |
| `14` | 7 | 1480.018 s | -176.000 | 13 (2), 17 (2), 27 (2), 2 (1) | 1 |
| `17` | 3 | 559.013 s | 3096.000 | 12 (1), 14 (1), 27 (1) | 0 |
| `18` | 1 | 980.004 s | -249.000 | 28 (1) | 0 |
| `2` | 1 | 3809.999 s | 275.000 | 17 (1) | 0 |
| `24` | 2 | 985.216 s | 176.000 | 14 (2) | 0 |
| `26` | 1 | 937.831 s | 2399.000 | 28 (1) | 0 |
| `27` | 3 | 233.040 s | -332.000 | 14 (3) | 0 |
| `28` | 2 | 35335.418 s | 3800.500 | 14 (1), 26 (1) | 0 |

## Actions vor und nach Boundarywechseln

Berücksichtigt wird die zeitlich nächste Action-Beobachtung innerhalb von drei Sekunden;
ein Wert mit exakt gleichem Recorderzeitpunkt gilt als gleichzeitig.

| Boundarywechsel | Davor | Gleichzeitig | Danach | Häufigkeit |
|---|---|---|---|---:|
| `0`→`24` | — | `8` | — | 2 |
| `12`→`18` | — | `8` | — | 1 |
| `13`→`1` | — | `8` | — | 2 |
| `14`→`13` | — | `8` | — | 2 |
| `14`→`17` | — | `-1` | — | 2 |
| `14`→`2` | — | `8` | — | 1 |
| `14`→`27` | — | `-1` | — | 1 |
| `14`→`27` | — | `8` | — | 1 |
| `17`→`12` | — | `8` | — | 1 |
| `17`→`14` | — | `-1` | — | 1 |
| `17`→`27` | — | `-1` | — | 1 |
| `18`→`28` | — | `-1` | — | 1 |
| `1`→`0` | — | `-1` | — | 1 |
| `24`→`14` | — | `8` | — | 2 |
| `26`→`28` | — | `5` | — | 1 |
| `27`→`14` | `5` | `-1` | — | 1 |
| `27`→`14` | — | `5` | — | 2 |
| `28`→`14` | — | `-1` | — | 1 |
| `28`→`26` | — | `8` | — | 1 |
| `2`→`17` | — | `8` | — | 1 |

## Byteanalyse `mapWorkPosition`

Gültige 128-Hexzeichen-Werte: 1357/1357. Bytepositionen sind nullbasiert. Die
Analyse beschreibt nur Änderungen; sie interpretiert das Format nicht. Eine Position
ist konstant bei 0 Wechseln, selten geändert bei einer Rate unter 0,1, sonst häufig.

| Byte | Vergleiche | Änderungen | Änderungsrate | Einordnung |
|---:|---:|---:|---:|---|
| 0 | 1355 | 552 | 0.407 | häufig geändert |
| 1 | 1355 | 552 | 0.407 | häufig geändert |
| 2 | 1355 | 552 | 0.407 | häufig geändert |
| 3 | 1355 | 557 | 0.411 | häufig geändert |
| 4 | 1355 | 0 | 0.000 | konstant |
| 5 | 1355 | 0 | 0.000 | konstant |
| 6 | 1355 | 0 | 0.000 | konstant |
| 7 | 1355 | 39 | 0.029 | selten geändert |
| 8 | 1355 | 0 | 0.000 | konstant |
| 9 | 1355 | 0 | 0.000 | konstant |
| 10 | 1355 | 0 | 0.000 | konstant |
| 11 | 1355 | 3 | 0.002 | selten geändert |
| 12 | 1355 | 0 | 0.000 | konstant |
| 13 | 1355 | 0 | 0.000 | konstant |
| 14 | 1355 | 0 | 0.000 | konstant |
| 15 | 1355 | 26 | 0.019 | selten geändert |
| 16 | 1355 | 0 | 0.000 | konstant |
| 17 | 1355 | 0 | 0.000 | konstant |
| 18 | 1355 | 637 | 0.470 | häufig geändert |
| 19 | 1355 | 1355 | 1.000 | häufig geändert |
| 20 | 1355 | 0 | 0.000 | konstant |
| 21 | 1355 | 0 | 0.000 | konstant |
| 22 | 1355 | 0 | 0.000 | konstant |
| 23 | 1355 | 0 | 0.000 | konstant |
| 24 | 1355 | 0 | 0.000 | konstant |
| 25 | 1355 | 0 | 0.000 | konstant |
| 26 | 1355 | 0 | 0.000 | konstant |
| 27 | 1355 | 0 | 0.000 | konstant |
| 28 | 1355 | 0 | 0.000 | konstant |
| 29 | 1355 | 0 | 0.000 | konstant |
| 30 | 1355 | 0 | 0.000 | konstant |
| 31 | 1355 | 0 | 0.000 | konstant |
| 32 | 1355 | 0 | 0.000 | konstant |
| 33 | 1355 | 0 | 0.000 | konstant |
| 34 | 1355 | 0 | 0.000 | konstant |
| 35 | 1355 | 0 | 0.000 | konstant |
| 36 | 1355 | 0 | 0.000 | konstant |
| 37 | 1355 | 0 | 0.000 | konstant |
| 38 | 1355 | 0 | 0.000 | konstant |
| 39 | 1355 | 0 | 0.000 | konstant |
| 40 | 1355 | 0 | 0.000 | konstant |
| 41 | 1355 | 0 | 0.000 | konstant |
| 42 | 1355 | 0 | 0.000 | konstant |
| 43 | 1355 | 0 | 0.000 | konstant |
| 44 | 1355 | 0 | 0.000 | konstant |
| 45 | 1355 | 0 | 0.000 | konstant |
| 46 | 1355 | 0 | 0.000 | konstant |
| 47 | 1355 | 0 | 0.000 | konstant |
| 48 | 1355 | 0 | 0.000 | konstant |
| 49 | 1355 | 0 | 0.000 | konstant |
| 50 | 1355 | 0 | 0.000 | konstant |
| 51 | 1355 | 0 | 0.000 | konstant |
| 52 | 1355 | 0 | 0.000 | konstant |
| 53 | 1355 | 0 | 0.000 | konstant |
| 54 | 1355 | 0 | 0.000 | konstant |
| 55 | 1355 | 0 | 0.000 | konstant |
| 56 | 1355 | 0 | 0.000 | konstant |
| 57 | 1355 | 0 | 0.000 | konstant |
| 58 | 1355 | 0 | 0.000 | konstant |
| 59 | 1355 | 0 | 0.000 | konstant |
| 60 | 1355 | 0 | 0.000 | konstant |
| 61 | 1355 | 0 | 0.000 | konstant |
| 62 | 1355 | 0 | 0.000 | konstant |
| 63 | 1355 | 0 | 0.000 | konstant |
