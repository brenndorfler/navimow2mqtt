# Discovery: Sequenzauffälligkeiten

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-08-09T17:28:29.938000Z`
- Analysierte Dateien: 20752
- Zeitraum: 2026-08-07T07:59:21.728000Z bis 2026-08-09T17:28:29.938000Z
- Geräte: 2
- Analyzer-Version: `0.1.0`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Auffälligkeiten sind reproduzierbare Seltenheitsheuristiken, keine Fehlerdiagnose und
keine Protokollinterpretation.

## Sehr seltene Zustände

Werte mit höchstens drei Beobachtungen:

| Feld | Wert | Beobachtungen |
|---|---|---:|
| `state.state` | `"isLifted"` | 1 |
| `location.currentMowBoundary` | `0` | 2 |

## Einmalige Zustandswechsel

| Feld | Übergang |
|---|---|
| `state.state` | `"isDocked"`→`"isDocking"` |
| `state.state` | `"isDocking"`→`"isRunning"` |
| `state.state` | `"isLifted"`→`"isRunning"` |
| `state.state` | `"isPaused"`→`"isDocked"` |
| `state.state` | `"isRunning"`→`"isLifted"` |
| `location.vehicleState` | `3`→`4` |
| `location.vehicleState` | `5`→`4` |
| `location.vehicleState` | `6`→`3` |
| `location.currentMowBoundary` | `1`→`0` |
| `location.currentMowBoundary` | `12`→`18` |
| `location.currentMowBoundary` | `14`→`2` |
| `location.currentMowBoundary` | `17`→`12` |
| `location.currentMowBoundary` | `17`→`14` |
| `location.currentMowBoundary` | `17`→`27` |
| `location.currentMowBoundary` | `18`→`28` |
| `location.currentMowBoundary` | `2`→`17` |
| `location.currentMowBoundary` | `26`→`28` |
| `location.currentMowBoundary` | `28`→`14` |
| `location.currentMowBoundary` | `28`→`26` |
| `location.partitionIds` | `[14]`→`[26,28]` |

## Semantisch unbekannte Übergänge

Für die numerischen Location-Felder ist keine Zustandsbedeutung belegt. Daher bleiben
sämtliche unterschiedlichen Kanten semantisch unbekannt; die vollständigen realen
Kanten und Häufigkeiten stehen in `discovery-sequences.md`.

| Feld | Verschiedene beobachtete Wechselkanten |
|---|---:|
| `location.vehicleState` | 16 |
| `location.type` | 12 |
| `location.action` | 6 |
| `location.subAction` | 0 |
| `location.currentMowBoundary` | 18 |
| `location.partitionIds` | 1 |

## Einmalige Sequenzen

Maximal 50 komprimierte Folgen je Länge und Feld werden gezeigt.

| Feld | Länge | Folge |
|---|---:|---|
| `state.state` | 3 | `"Self-Checking"→"isDocked"→"Self-Checking"` |
| `state.state` | 3 | `"Self-Checking"→"isDocked"→"isRunning"` |
| `state.state` | 3 | `"isDocked"→"isDocking"→"isDocked"` |
| `state.state` | 3 | `"isDocked"→"isRunning"→"isLifted"` |
| `state.state` | 3 | `"isDocking"→"isDocked"→"Self-Checking"` |
| `state.state` | 3 | `"isDocking"→"isDocked"→"isDocking"` |
| `state.state` | 3 | `"isDocking"→"isPaused"→"isRunning"` |
| `state.state` | 3 | `"isDocking"→"isRunning"→"isDocking"` |
| `state.state` | 3 | `"isLifted"→"isRunning"→"isDocking"` |
| `state.state` | 3 | `"isPaused"→"isDocked"→"isRunning"` |
| `state.state` | 3 | `"isPaused"→"isRunning"→"isDocking"` |
| `state.state` | 3 | `"isRunning"→"isDocking"→"isRunning"` |
| `state.state` | 3 | `"isRunning"→"isLifted"→"isRunning"` |
| `state.state` | 3 | `"isRunning"→"isPaused"→"isDocked"` |
| `state.state` | 4 | `"Self-Checking"→"isDocked"→"Self-Checking"→"isDocked"` |
| `state.state` | 4 | `"Self-Checking"→"isDocked"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isDocked"→"Self-Checking"→"isDocked"→"Self-Checking"` |
| `state.state` | 4 | `"isDocked"→"Self-Checking"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"isDocked"→"isDocking"→"isDocked"→"isIdel"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isDocking"→"isRunning"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isLifted"→"isRunning"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isPaused"→"isDocked"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isPaused"→"isRunning"` |
| `state.state` | 4 | `"isDocking"→"isDocked"→"Self-Checking"→"isDocked"` |
| `state.state` | 4 | `"isDocking"→"isDocked"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isDocking"→"isDocked"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isDocking"→"isDocked"→"isRunning"→"isIdel"` |
| `state.state` | 4 | `"isDocking"→"isDocked"→"isRunning"→"isLifted"` |
| `state.state` | 4 | `"isDocking"→"isDocked"→"isRunning"→"isPaused"` |
| `state.state` | 4 | `"isDocking"→"isPaused"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isDocking"→"isPaused"→"isRunning"→"isPaused"` |
| `state.state` | 4 | `"isDocking"→"isRunning"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isIdel"→"isDocked"→"isRunning"→"isIdel"` |
| `state.state` | 4 | `"isIdel"→"isDocking"→"isDocked"→"isDocking"` |
| `state.state` | 4 | `"isIdel"→"isDocking"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"isLifted"→"isRunning"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isPaused"→"isDocked"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isPaused"→"isDocking"→"isPaused"→"isRunning"` |
| `state.state` | 4 | `"isPaused"→"isRunning"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isPaused"→"isRunning"→"isPaused"→"isDocking"` |
| `state.state` | 4 | `"isPaused"→"isRunning"→"isPaused"→"isRunning"` |
| `state.state` | 4 | `"isRunning"→"isDocking"→"isDocked"→"Self-Checking"` |
| `state.state` | 4 | `"isRunning"→"isDocking"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isRunning"→"isLifted"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isRunning"→"isPaused"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"isRunning"→"isPaused"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isRunning"→"isPaused"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isRunning"→"isPaused"→"isRunning"→"isPaused"` |
| `location.vehicleState` | 3 | `3→2→5` |
| `location.vehicleState` | 3 | `3→4→3` |
| `location.vehicleState` | 3 | `4→5→4` |
| `location.vehicleState` | 3 | `5→2→4` |
| `location.vehicleState` | 3 | `5→2→5` |
| `location.vehicleState` | 3 | `5→3→4` |
| `location.vehicleState` | 3 | `5→4→5` |
| `location.vehicleState` | 3 | `5→6→3` |
| `location.vehicleState` | 3 | `6→3→5` |
| `location.vehicleState` | 4 | `2→3→2→5` |
| `location.vehicleState` | 4 | `2→5→6→3` |
| `location.vehicleState` | 4 | `2→5→6→5` |
| `location.vehicleState` | 4 | `3→2→5→6` |
| `location.vehicleState` | 4 | `3→4→3→5` |
| `location.vehicleState` | 4 | `3→5→2→1` |
| `location.vehicleState` | 4 | `3→5→2→5` |
| `location.vehicleState` | 4 | `3→5→3→4` |
| `location.vehicleState` | 4 | `4→3→5→2` |
| `location.vehicleState` | 4 | `4→5→2→4` |
| `location.vehicleState` | 4 | `4→5→4→5` |
| `location.vehicleState` | 4 | `5→2→4→5` |
| `location.vehicleState` | 4 | `5→2→5→6` |
| `location.vehicleState` | 4 | `5→3→4→3` |
| `location.vehicleState` | 4 | `5→3→5→6` |
| `location.vehicleState` | 4 | `5→4→5→2` |
| `location.vehicleState` | 4 | `5→6→3→5` |
| `location.vehicleState` | 4 | `6→3→5→6` |
| `location.type` | 3 | `2→4→1` |
| `location.type` | 3 | `4→3→2` |
| `location.type` | 4 | `1→2→4→1` |
| `location.type` | 4 | `1→4→3→2` |
| `location.type` | 4 | `2→1→3→4` |
| `location.type` | 4 | `2→3→1→3` |
| `location.type` | 4 | `2→4→1→3` |
| `location.type` | 4 | `3→1→2→3` |
| `location.type` | 4 | `4→1→3→2` |
| `location.type` | 4 | `4→1→4→2` |
| `location.type` | 4 | `4→1→4→3` |
| `location.type` | 4 | `4→2→1→2` |
| `location.type` | 4 | `4→2→1→3` |
| `location.type` | 4 | `4→2→1→4` |
| `location.type` | 4 | `4→3→1→2` |
| `location.type` | 4 | `4→3→2→1` |
| `location.currentMowBoundary` | 3 | `1→0→24` |
| `location.currentMowBoundary` | 3 | `12→18→28` |
| `location.currentMowBoundary` | 3 | `13→1→0` |
| `location.currentMowBoundary` | 3 | `14→17→12` |
| `location.currentMowBoundary` | 3 | `14→17→14` |
| `location.currentMowBoundary` | 3 | `14→2→17` |
| `location.currentMowBoundary` | 3 | `17→12→18` |
| `location.currentMowBoundary` | 3 | `17→14→27` |
| `location.currentMowBoundary` | 3 | `17→27→14` |
| `location.currentMowBoundary` | 3 | `18→28→26` |
| `location.currentMowBoundary` | 3 | `2→17→27` |
| `location.currentMowBoundary` | 3 | `26→28→14` |
| `location.currentMowBoundary` | 3 | `27→14→17` |
| `location.currentMowBoundary` | 3 | `27→14→2` |
| `location.currentMowBoundary` | 3 | `28→14→27` |
| `location.currentMowBoundary` | 3 | `28→26→28` |
| `location.currentMowBoundary` | 4 | `1→0→24→14` |
| `location.currentMowBoundary` | 4 | `12→18→28→26` |
| `location.currentMowBoundary` | 4 | `13→1→0→24` |
| `location.currentMowBoundary` | 4 | `14→13→1→0` |
| `location.currentMowBoundary` | 4 | `14→17→12→18` |
| `location.currentMowBoundary` | 4 | `14→17→14→27` |
| `location.currentMowBoundary` | 4 | `14→2→17→27` |
| `location.currentMowBoundary` | 4 | `14→27→14→2` |
| `location.currentMowBoundary` | 4 | `17→12→18→28` |
| `location.currentMowBoundary` | 4 | `17→14→27→14` |
| `location.currentMowBoundary` | 4 | `17→27→14→17` |
| `location.currentMowBoundary` | 4 | `18→28→26→28` |
| `location.currentMowBoundary` | 4 | `2→17→27→14` |
| `location.currentMowBoundary` | 4 | `26→28→14→27` |
| `location.currentMowBoundary` | 4 | `27→14→17→12` |
| `location.currentMowBoundary` | 4 | `27→14→2→17` |
| `location.currentMowBoundary` | 4 | `28→14→27→14` |
| `location.currentMowBoundary` | 4 | `28→26→28→14` |

## Möglicherweise inkonsistente Rücksprung-Kandidaten

Folgen `A→B→A` sind nicht automatisch inkonsistent; sie werden nur als auffällige
kurze Rücksprünge inventarisiert.

| Feld | Folge | Häufigkeit |
|---|---|---:|
| `state.state` | `"Self-Checking"→"isDocked"→"Self-Checking"` | 1 |
| `state.state` | `"isDocked"→"Self-Checking"→"isDocked"` | 2 |
| `state.state` | `"isDocked"→"isDocking"→"isDocked"` | 1 |
| `state.state` | `"isDocked"→"isIdel"→"isDocked"` | 14 |
| `state.state` | `"isDocking"→"isDocked"→"isDocking"` | 1 |
| `state.state` | `"isDocking"→"isPaused"→"isDocking"` | 4 |
| `state.state` | `"isDocking"→"isRunning"→"isDocking"` | 1 |
| `state.state` | `"isIdel"→"isRunning"→"isIdel"` | 5 |
| `state.state` | `"isPaused"→"isDocking"→"isPaused"` | 5 |
| `state.state` | `"isPaused"→"isRunning"→"isPaused"` | 2 |
| `state.state` | `"isRunning"→"isDocking"→"isRunning"` | 1 |
| `state.state` | `"isRunning"→"isIdel"→"isRunning"` | 5 |
| `state.state` | `"isRunning"→"isLifted"→"isRunning"` | 1 |
| `state.state` | `"isRunning"→"isPaused"→"isRunning"` | 2 |
| `location.vehicleState` | `2→3→2` | 12 |
| `location.vehicleState` | `3→4→3` | 1 |
| `location.vehicleState` | `3→5→3` | 8 |
| `location.vehicleState` | `4→5→4` | 1 |
| `location.vehicleState` | `5→2→5` | 1 |
| `location.vehicleState` | `5→3→5` | 10 |
| `location.vehicleState` | `5→4→5` | 1 |
| `location.vehicleState` | `5→6→5` | 3 |
| `location.type` | `1→2→1` | 1326 |
| `location.type` | `1→3→1` | 590 |
| `location.type` | `1→4→1` | 31 |
| `location.type` | `2→1→2` | 1232 |
| `location.type` | `3→1→3` | 493 |
| `location.type` | `3→4→3` | 8 |
| `location.type` | `4→1→4` | 10 |
| `location.type` | `4→3→4` | 2 |
| `location.action` | `-1→5→-1` | 257 |
| `location.action` | `-1→8→-1` | 14 |
| `location.action` | `5→-1→5` | 242 |
| `location.currentMowBoundary` | `14→17→14` | 1 |
| `location.currentMowBoundary` | `14→27→14` | 2 |
| `location.currentMowBoundary` | `28→26→28` | 1 |
