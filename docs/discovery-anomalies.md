# Discovery: Sequenzauffälligkeiten

> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine
> Protokollspezifikation.

- Generierungszeit/Datenstand: `2026-09-08T19:16:48.432000Z`
- Analysierte Dateien: 369263
- Zeitraum: 2026-08-10T22:45:04.141000Z bis 2026-09-08T19:16:48.432000Z
- Geräte: 2
- Analyzer-Version: `0.6.2`
- Optionen: `correlation_window_seconds=5; device=-; since=-; until=-; include_device_ids=false`

Auffälligkeiten sind reproduzierbare Seltenheitsheuristiken, keine Fehlerdiagnose und
keine Protokollinterpretation.

## Sehr seltene Zustände

Werte mit höchstens drei Beobachtungen:

| Feld | Wert | Beobachtungen |
|---|---|---:|
| `location.partitionIds` | `[58]` | 1 |

## Einmalige Zustandswechsel

| Feld | Übergang |
|---|---|
| `state.state` | `"Error"`→`"Self-Checking"` |
| `state.state` | `"inSoftwareUpdate"`→`"Self-Checking"` |
| `state.state` | `"isDocking"`→`"Error"` |
| `state.state` | `"isDocking"`→`"isPaused"` |
| `state.state` | `"isDocking"`→`"isRunning"` |
| `state.state` | `"isIdel"`→`"Self-Checking"` |
| `state.state` | `"isIdel"`→`"isPaused"` |
| `state.state` | `"isLifted"`→`"isDocked"` |
| `state.state` | `"isMapping"`→`"isRunning"` |
| `state.state` | `"isPaused"`→`"isDocking"` |
| `state.state` | `"isPaused"`→`"isIdel"` |
| `state.state` | `"isPaused"`→`"isLifted"` |
| `state.state` | `"isRunning"`→`"isDocked"` |
| `state.state` | `"isRunning"`→`"isMapping"` |
| `location.vehicleState` | `1`→`3` |
| `location.vehicleState` | `1`→`5` |
| `location.vehicleState` | `2`→`6` |
| `location.vehicleState` | `3`→`6` |
| `location.vehicleState` | `5`→`1` |
| `location.vehicleState` | `6`→`1` |
| `location.vehicleState` | `6`→`3` |
| `location.vehicleState` | `8`→`2` |
| `location.vehicleState` | `8`→`3` |
| `location.currentMowBoundary` | `0`→`26` |
| `location.currentMowBoundary` | `12`→`17` |
| `location.currentMowBoundary` | `12`→`28` |
| `location.currentMowBoundary` | `14`→`27` |
| `location.currentMowBoundary` | `17`→`27` |
| `location.currentMowBoundary` | `17`→`28` |
| `location.currentMowBoundary` | `18`→`26` |
| `location.currentMowBoundary` | `26`→`0` |
| `location.currentMowBoundary` | `27`→`0` |
| `location.currentMowBoundary` | `27`→`12` |
| `location.currentMowBoundary` | `27`→`18` |
| `location.currentMowBoundary` | `58`→`0` |
| `location.partitionIds` | `[1,13,14,24]`→`[1,13,14,24,58]` |
| `location.partitionIds` | `[1,13,14,24]`→`[58]` |
| `location.partitionIds` | `[2,14,17,18,26,27,28]`→`[12]` |
| `location.partitionIds` | `[2,14,17,18,26,27,28]`→`[2,14,17,18,26,28]` |
| `location.partitionIds` | `[2,14,17,18,26,28]`→`[2,14,17,18,26,27,28]` |
| `location.partitionIds` | `[2,14,18,26,27]`→`[2]` |
| `location.partitionIds` | `[2,18,26,28]`→`[2,14,18,26,27]` |
| `location.partitionIds` | `[2]`→`[2,14,17,18,26,27,28]` |
| `location.partitionIds` | `[58]`→`[1,13,14,24]` |

## Semantisch unbekannte Übergänge

Für die numerischen Location-Felder ist keine Zustandsbedeutung belegt. Daher bleiben
sämtliche unterschiedlichen Kanten semantisch unbekannt; die vollständigen realen
Kanten und Häufigkeiten stehen in `discovery-sequences.md`.

| Feld | Verschiedene beobachtete Wechselkanten |
|---|---:|
| `location.vehicleState` | 28 |
| `location.type` | 12 |
| `location.action` | 6 |
| `location.subAction` | 0 |
| `location.currentMowBoundary` | 61 |
| `location.partitionIds` | 11 |

## Einmalige Sequenzen

Maximal 50 komprimierte Folgen je Länge und Feld werden gezeigt.

| Feld | Länge | Folge |
|---|---:|---|
| `state.state` | 3 | `"Error"→"Self-Checking"→"isIdel"` |
| `state.state` | 3 | `"Self-Checking"→"isDocked"→"inSoftwareUpdate"` |
| `state.state` | 3 | `"Self-Checking"→"isIdel"→"isDocking"` |
| `state.state` | 3 | `"Self-Checking"→"isIdel"→"isMapping"` |
| `state.state` | 3 | `"inSoftwareUpdate"→"Self-Checking"→"isDocked"` |
| `state.state` | 3 | `"isDocked"→"inSoftwareUpdate"→"Self-Checking"` |
| `state.state` | 3 | `"isDocked"→"isIdel"→"isLifted"` |
| `state.state` | 3 | `"isDocked"→"isIdel"→"isPaused"` |
| `state.state` | 3 | `"isDocked"→"isRunning"→"isDocked"` |
| `state.state` | 3 | `"isDocked"→"isRunning"→"isIdel"` |
| `state.state` | 3 | `"isDocking"→"Error"→"Self-Checking"` |
| `state.state` | 3 | `"isDocking"→"isPaused"→"isIdel"` |
| `state.state` | 3 | `"isDocking"→"isRunning"→"isDocking"` |
| `state.state` | 3 | `"isIdel"→"Self-Checking"→"isIdel"` |
| `state.state` | 3 | `"isIdel"→"isDocking"→"isPaused"` |
| `state.state` | 3 | `"isIdel"→"isLifted"→"isDocked"` |
| `state.state` | 3 | `"isIdel"→"isMapping"→"isRunning"` |
| `state.state` | 3 | `"isIdel"→"isPaused"→"isRunning"` |
| `state.state` | 3 | `"isIdel"→"isRunning"→"isDocking"` |
| `state.state` | 3 | `"isIdel"→"isRunning"→"isPaused"` |
| `state.state` | 3 | `"isLifted"→"isDocked"→"isRunning"` |
| `state.state` | 3 | `"isLifted"→"isIdel"→"Self-Checking"` |
| `state.state` | 3 | `"isLifted"→"isIdel"→"isRunning"` |
| `state.state` | 3 | `"isMapping"→"isDocked"→"isIdel"` |
| `state.state` | 3 | `"isMapping"→"isRunning"→"isMapping"` |
| `state.state` | 3 | `"isPaused"→"isDocking"→"isDocked"` |
| `state.state` | 3 | `"isPaused"→"isIdel"→"isMapping"` |
| `state.state` | 3 | `"isPaused"→"isLifted"→"isIdel"` |
| `state.state` | 3 | `"isRunning"→"isDocked"→"isRunning"` |
| `state.state` | 3 | `"isRunning"→"isDocking"→"Error"` |
| `state.state` | 3 | `"isRunning"→"isDocking"→"isRunning"` |
| `state.state` | 3 | `"isRunning"→"isIdel"→"isMapping"` |
| `state.state` | 3 | `"isRunning"→"isIdel"→"isRunning"` |
| `state.state` | 3 | `"isRunning"→"isLifted"→"isIdel"` |
| `state.state` | 3 | `"isRunning"→"isMapping"→"isIdel"` |
| `state.state` | 3 | `"isRunning"→"isPaused"→"isDocking"` |
| `state.state` | 3 | `"isRunning"→"isPaused"→"isLifted"` |
| `state.state` | 4 | `"Error"→"Self-Checking"→"isIdel"→"isDocking"` |
| `state.state` | 4 | `"Error"→"isMapping"→"isDocked"→"isMapping"` |
| `state.state` | 4 | `"Error"→"isMapping"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"Self-Checking"→"isDocked"→"inSoftwareUpdate"→"isDocked"` |
| `state.state` | 4 | `"Self-Checking"→"isIdel"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"Self-Checking"→"isIdel"→"isMapping"→"isRunning"` |
| `state.state` | 4 | `"inSoftwareUpdate"→"Self-Checking"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"inSoftwareUpdate"→"isDocked"→"inSoftwareUpdate"→"Self-Checking"` |
| `state.state` | 4 | `"inSoftwareUpdate"→"isDocked"→"inSoftwareUpdate"→"isDocked"` |
| `state.state` | 4 | `"isDocked"→"Self-Checking"→"isDocked"→"inSoftwareUpdate"` |
| `state.state` | 4 | `"isDocked"→"inSoftwareUpdate"→"Self-Checking"→"isDocked"` |
| `state.state` | 4 | `"isDocked"→"isDocking"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"isDocked"→"isIdel"→"isLifted"→"isIdel"` |
| `state.state` | 4 | `"isDocked"→"isIdel"→"isPaused"→"isRunning"` |
| `state.state` | 4 | `"isDocked"→"isMapping"→"isDocked"→"isIdel"` |
| `state.state` | 4 | `"isDocked"→"isMapping"→"isDocked"→"isMapping"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isDocking"→"Error"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isDocking"→"isRunning"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isIdel"→"isDocking"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isLifted"→"isIdel"` |
| `state.state` | 4 | `"isDocked"→"isRunning"→"isPaused"→"isLifted"` |
| `state.state` | 4 | `"isDocking"→"Error"→"Self-Checking"→"isIdel"` |
| `state.state` | 4 | `"isDocking"→"isDocked"→"isIdel"→"isLifted"` |
| `state.state` | 4 | `"isDocking"→"isPaused"→"isIdel"→"isMapping"` |
| `state.state` | 4 | `"isDocking"→"isRunning"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isIdel"→"Self-Checking"→"isIdel"→"isMapping"` |
| `state.state` | 4 | `"isIdel"→"isDocked"→"isMapping"→"Error"` |
| `state.state` | 4 | `"isIdel"→"isDocked"→"isRunning"→"isIdel"` |
| `state.state` | 4 | `"isIdel"→"isDocked"→"isRunning"→"isLifted"` |
| `state.state` | 4 | `"isIdel"→"isDocking"→"isDocked"→"inSoftwareUpdate"` |
| `state.state` | 4 | `"isIdel"→"isDocking"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"isIdel"→"isDocking"→"isPaused"→"isIdel"` |
| `state.state` | 4 | `"isIdel"→"isLifted"→"isDocked"→"isRunning"` |
| `state.state` | 4 | `"isIdel"→"isLifted"→"isIdel"→"Self-Checking"` |
| `state.state` | 4 | `"isIdel"→"isLifted"→"isIdel"→"isRunning"` |
| `state.state` | 4 | `"isIdel"→"isMapping"→"isRunning"→"isMapping"` |
| `state.state` | 4 | `"isIdel"→"isPaused"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isIdel"→"isRunning"→"isDocking"→"isDocked"` |
| `state.state` | 4 | `"isIdel"→"isRunning"→"isIdel"→"isDocking"` |
| `state.state` | 4 | `"isIdel"→"isRunning"→"isIdel"→"isMapping"` |
| `state.state` | 4 | `"isIdel"→"isRunning"→"isIdel"→"isRunning"` |
| `state.state` | 4 | `"isIdel"→"isRunning"→"isPaused"→"isRunning"` |
| `state.state` | 4 | `"isLifted"→"isDocked"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isLifted"→"isIdel"→"Self-Checking"→"isIdel"` |
| `state.state` | 4 | `"isLifted"→"isIdel"→"isLifted"→"isDocked"` |
| `state.state` | 4 | `"isLifted"→"isIdel"→"isRunning"→"isDocking"` |
| `state.state` | 4 | `"isMapping"→"isDocked"→"isIdel"→"isPaused"` |
| `state.state` | 4 | `"isMapping"→"isDocked"→"isMapping"→"Error"` |
| `state.state` | 4 | `"isMapping"→"isDocked"→"isMapping"→"isDocked"` |
| `location.vehicleState` | 3 | `1→3→4` |
| `location.vehicleState` | 3 | `1→5→6` |
| `location.vehicleState` | 3 | `1→6→1` |
| `location.vehicleState` | 3 | `1→8→2` |
| `location.vehicleState` | 3 | `1→8→3` |
| `location.vehicleState` | 3 | `2→1→3` |
| `location.vehicleState` | 3 | `2→1→5` |
| `location.vehicleState` | 3 | `2→6→2` |
| `location.vehicleState` | 3 | `3→2→6` |
| `location.vehicleState` | 3 | `3→5→3` |
| `location.vehicleState` | 3 | `3→5→6` |
| `location.vehicleState` | 3 | `3→6→3` |
| `location.vehicleState` | 3 | `4→3→2` |
| `location.vehicleState` | 3 | `4→5→1` |
| `location.vehicleState` | 3 | `4→5→3` |
| `location.vehicleState` | 3 | `5→1→4` |
| `location.vehicleState` | 3 | `5→3→6` |
| `location.vehicleState` | 3 | `6→1→2` |
| `location.vehicleState` | 3 | `6→3→5` |
| `location.vehicleState` | 3 | `8→1→4` |
| `location.vehicleState` | 3 | `8→2→1` |
| `location.vehicleState` | 3 | `8→3→2` |
| `location.vehicleState` | 4 | `1→3→4→5` |
| `location.vehicleState` | 4 | `1→4→5→1` |
| `location.vehicleState` | 4 | `1→4→5→3` |
| `location.vehicleState` | 4 | `1→5→6→5` |
| `location.vehicleState` | 4 | `1→6→1→2` |
| `location.vehicleState` | 4 | `1→8→1→4` |
| `location.vehicleState` | 4 | `1→8→2→1` |
| `location.vehicleState` | 4 | `1→8→3→2` |
| `location.vehicleState` | 4 | `2→1→2→4` |
| `location.vehicleState` | 4 | `2→1→3→4` |
| `location.vehicleState` | 4 | `2→1→5→6` |
| `location.vehicleState` | 4 | `2→1→6→1` |
| `location.vehicleState` | 4 | `2→1→8→2` |
| `location.vehicleState` | 4 | `2→3→2→6` |
| `location.vehicleState` | 4 | `2→4→3→2` |
| `location.vehicleState` | 4 | `2→6→2→1` |
| `location.vehicleState` | 4 | `3→2→1→5` |
| `location.vehicleState` | 4 | `3→2→6→2` |
| `location.vehicleState` | 4 | `3→5→3→6` |
| `location.vehicleState` | 4 | `3→5→6→5` |
| `location.vehicleState` | 4 | `3→6→3→5` |
| `location.vehicleState` | 4 | `4→3→2→1` |
| `location.vehicleState` | 4 | `4→5→1→4` |
| `location.vehicleState` | 4 | `4→5→3→5` |
| `location.vehicleState` | 4 | `5→1→4→5` |
| `location.vehicleState` | 4 | `5→2→1→8` |
| `location.vehicleState` | 4 | `5→3→5→3` |
| `location.vehicleState` | 4 | `5→3→6→3` |
| `location.vehicleState` | 4 | `6→1→2→4` |
| `location.vehicleState` | 4 | `6→2→1→3` |
| `location.vehicleState` | 4 | `6→2→1→6` |
| `location.vehicleState` | 4 | `6→3→5→6` |
| `location.vehicleState` | 4 | `8→1→4→5` |
| `location.vehicleState` | 4 | `8→1→8→1` |
| `location.vehicleState` | 4 | `8→1→8→3` |
| `location.vehicleState` | 4 | `8→2→1→4` |
| `location.vehicleState` | 4 | `8→3→2→1` |
| `location.type` | 3 | `2→3→2` |
| `location.type` | 4 | `1→2→3→2` |
| `location.type` | 4 | `1→3→2→3` |
| `location.type` | 4 | `2→3→2→1` |
| `location.type` | 4 | `2→3→4→2` |
| `location.type` | 4 | `2→3→4→3` |
| `location.type` | 4 | `2→4→3→2` |
| `location.type` | 4 | `3→2→3→1` |
| `location.type` | 4 | `4→2→3→4` |
| `location.type` | 4 | `4→2→4→3` |
| `location.action` | 4 | `8→5→-1→8` |
| `location.currentMowBoundary` | 3 | `0→12→0` |
| `location.currentMowBoundary` | 3 | `0→12→18` |
| `location.currentMowBoundary` | 3 | `0→12→28` |
| `location.currentMowBoundary` | 3 | `0→14→2` |
| `location.currentMowBoundary` | 3 | `0→14→28` |
| `location.currentMowBoundary` | 3 | `0→17→14` |
| `location.currentMowBoundary` | 3 | `0→17→18` |
| `location.currentMowBoundary` | 3 | `0→26→14` |
| `location.currentMowBoundary` | 3 | `0→58→0` |
| `location.currentMowBoundary` | 3 | `1→0→1` |
| `location.currentMowBoundary` | 3 | `12→0→12` |
| `location.currentMowBoundary` | 3 | `12→0→17` |
| `location.currentMowBoundary` | 3 | `12→17→18` |
| `location.currentMowBoundary` | 3 | `12→18→2` |
| `location.currentMowBoundary` | 3 | `14→12→14` |
| `location.currentMowBoundary` | 3 | `14→12→27` |
| `location.currentMowBoundary` | 3 | `14→18→0` |
| `location.currentMowBoundary` | 3 | `14→18→2` |
| `location.currentMowBoundary` | 3 | `14→27→18` |
| `location.currentMowBoundary` | 3 | `17→14→12` |
| `location.currentMowBoundary` | 3 | `17→18→0` |
| `location.currentMowBoundary` | 3 | `17→18→14` |
| `location.currentMowBoundary` | 3 | `17→18→2` |
| `location.currentMowBoundary` | 3 | `17→27→12` |
| `location.currentMowBoundary` | 3 | `17→28→14` |
| `location.currentMowBoundary` | 3 | `18→0→12` |
| `location.currentMowBoundary` | 3 | `18→0→17` |
| `location.currentMowBoundary` | 3 | `18→14→12` |
| `location.currentMowBoundary` | 3 | `18→14→2` |
| `location.currentMowBoundary` | 3 | `18→2→27` |
| `location.currentMowBoundary` | 3 | `18→26→14` |
| `location.currentMowBoundary` | 3 | `2→0→12` |
| `location.currentMowBoundary` | 3 | `2→0→26` |
| `location.currentMowBoundary` | 3 | `2→14→2` |
| `location.currentMowBoundary` | 3 | `2→27→0` |
| `location.currentMowBoundary` | 3 | `2→28→0` |
| `location.currentMowBoundary` | 3 | `26→0→12` |
| `location.currentMowBoundary` | 3 | `26→12→0` |
| `location.currentMowBoundary` | 3 | `26→12→17` |
| `location.currentMowBoundary` | 3 | `26→17→18` |
| `location.currentMowBoundary` | 3 | `26→17→27` |
| `location.currentMowBoundary` | 3 | `26→17→28` |
| `location.currentMowBoundary` | 3 | `26→18→14` |
| `location.currentMowBoundary` | 3 | `26→18→26` |
| `location.currentMowBoundary` | 3 | `26→28→14` |
| `location.currentMowBoundary` | 3 | `27→0→14` |
| `location.currentMowBoundary` | 3 | `27→12→27` |
| `location.currentMowBoundary` | 3 | `27→14→17` |
| `location.currentMowBoundary` | 3 | `27→14→2` |
| `location.currentMowBoundary` | 3 | `27→18→2` |
| `location.currentMowBoundary` | 4 | `0→12→0→12` |
| `location.currentMowBoundary` | 4 | `0→12→18→2` |
| `location.currentMowBoundary` | 4 | `0→14→18→0` |
| `location.currentMowBoundary` | 4 | `0→14→2→28` |
| `location.currentMowBoundary` | 4 | `0→14→28→26` |
| `location.currentMowBoundary` | 4 | `0→17→14→2` |
| `location.currentMowBoundary` | 4 | `0→17→18→2` |
| `location.currentMowBoundary` | 4 | `0→26→14→18` |
| `location.currentMowBoundary` | 4 | `0→28→26→14` |
| `location.currentMowBoundary` | 4 | `0→28→26→17` |
| `location.currentMowBoundary` | 4 | `0→28→26→18` |
| `location.currentMowBoundary` | 4 | `0→58→0→58` |
| `location.currentMowBoundary` | 4 | `1→0→1→58` |
| `location.currentMowBoundary` | 4 | `1→0→58→0` |
| `location.currentMowBoundary` | 4 | `12→0→12→28` |
| `location.currentMowBoundary` | 4 | `12→0→17→18` |
| `location.currentMowBoundary` | 4 | `12→14→18→2` |
| `location.currentMowBoundary` | 4 | `12→17→18→14` |
| `location.currentMowBoundary` | 4 | `12→18→2→14` |
| `location.currentMowBoundary` | 4 | `13→1→0→1` |
| `location.currentMowBoundary` | 4 | `14→12→14→18` |
| `location.currentMowBoundary` | 4 | `14→12→27→17` |
| `location.currentMowBoundary` | 4 | `14→18→0→17` |
| `location.currentMowBoundary` | 4 | `14→18→2→14` |
| `location.currentMowBoundary` | 4 | `14→2→0→12` |
| `location.currentMowBoundary` | 4 | `14→2→0→14` |
| `location.currentMowBoundary` | 4 | `14→2→28→0` |
| `location.currentMowBoundary` | 4 | `14→27→18→2` |
| `location.currentMowBoundary` | 4 | `17→14→12→14` |
| `location.currentMowBoundary` | 4 | `17→18→0→12` |
| `location.currentMowBoundary` | 4 | `17→18→14→2` |
| `location.currentMowBoundary` | 4 | `17→18→2→27` |
| `location.currentMowBoundary` | 4 | `17→27→12→27` |
| `location.currentMowBoundary` | 4 | `17→28→14→27` |
| `location.currentMowBoundary` | 4 | `18→0→12→18` |
| `location.currentMowBoundary` | 4 | `18→0→17→14` |
| `location.currentMowBoundary` | 4 | `18→14→12→27` |
| `location.currentMowBoundary` | 4 | `18→14→2→27` |
| `location.currentMowBoundary` | 4 | `18→2→14→2` |
| `location.currentMowBoundary` | 4 | `18→2→27→0` |
| `location.currentMowBoundary` | 4 | `18→26→14→18` |
| `location.currentMowBoundary` | 4 | `2→0→12→0` |
| `location.currentMowBoundary` | 4 | `2→0→14→2` |
| `location.currentMowBoundary` | 4 | `2→0→26→14` |
| `location.currentMowBoundary` | 4 | `2→14→2→27` |
| `location.currentMowBoundary` | 4 | `2→27→0→14` |
| `location.currentMowBoundary` | 4 | `2→28→0→28` |
| `location.currentMowBoundary` | 4 | `2→28→26→0` |
| `location.currentMowBoundary` | 4 | `26→0→12→14` |
| `location.currentMowBoundary` | 4 | `26→12→0→17` |
| `location.partitionIds` | 3 | `[1,13,14,24]→[58]→[1,13,14,24]` |
| `location.partitionIds` | 3 | `[12]→[2,14,17,18,26,28]→[2,14,17,18,26,27,28]` |
| `location.partitionIds` | 3 | `[2,14,17,18,26,27,28]→[12]→[2,14,17,18,26,28]` |
| `location.partitionIds` | 3 | `[2,14,17,18,26,27,28]→[2,14,17,18,26,28]→[12]` |
| `location.partitionIds` | 3 | `[2,14,17,18,26,28]→[2,14,17,18,26,27,28]→[2,14,17,18,26,28]` |
| `location.partitionIds` | 3 | `[2,14,18,26,27]→[2]→[2,14,17,18,26,27,28]` |
| `location.partitionIds` | 3 | `[2,18,26,28]→[2,14,18,26,27]→[2]` |
| `location.partitionIds` | 3 | `[2]→[2,14,17,18,26,27,28]→[12]` |
| `location.partitionIds` | 3 | `[58]→[1,13,14,24]→[1,13,14,24,58]` |
| `location.partitionIds` | 4 | `[1,13,14,24]→[58]→[1,13,14,24]→[1,13,14,24,58]` |
| `location.partitionIds` | 4 | `[12]→[2,14,17,18,26,28]→[2,14,17,18,26,27,28]→[2,14,17,18,26,28]` |
| `location.partitionIds` | 4 | `[2,14,17,18,26,27,28]→[12]→[2,14,17,18,26,28]→[2,14,17,18,26,27,28]` |
| `location.partitionIds` | 4 | `[2,14,17,18,26,27,28]→[2,14,17,18,26,28]→[12]→[2,14,17,18,26,28]` |
| `location.partitionIds` | 4 | `[2,14,17,18,26,28]→[2,14,17,18,26,27,28]→[2,14,17,18,26,28]→[12]` |
| `location.partitionIds` | 4 | `[2,14,18,26,27]→[2]→[2,14,17,18,26,27,28]→[12]` |
| `location.partitionIds` | 4 | `[2,18,26,28]→[2,14,18,26,27]→[2]→[2,14,17,18,26,27,28]` |
| `location.partitionIds` | 4 | `[2]→[2,14,17,18,26,27,28]→[12]→[2,14,17,18,26,28]` |

## Möglicherweise inkonsistente Rücksprung-Kandidaten

Folgen `A→B→A` sind nicht automatisch inkonsistent; sie werden nur als auffällige
kurze Rücksprünge inventarisiert.

| Feld | Folge | Häufigkeit |
|---|---|---:|
| `state.state` | `"Error"→"isMapping"→"Error"` | 2 |
| `state.state` | `"Self-Checking"→"isDocked"→"Self-Checking"` | 8 |
| `state.state` | `"inSoftwareUpdate"→"isDocked"→"inSoftwareUpdate"` | 2 |
| `state.state` | `"isDocked"→"Self-Checking"→"isDocked"` | 30 |
| `state.state` | `"isDocked"→"inSoftwareUpdate"→"isDocked"` | 5 |
| `state.state` | `"isDocked"→"isDocking"→"isDocked"` | 10 |
| `state.state` | `"isDocked"→"isIdel"→"isDocked"` | 89 |
| `state.state` | `"isDocked"→"isMapping"→"isDocked"` | 4 |
| `state.state` | `"isDocked"→"isRunning"→"isDocked"` | 1 |
| `state.state` | `"isDocking"→"isDocked"→"isDocking"` | 10 |
| `state.state` | `"isDocking"→"isRunning"→"isDocking"` | 1 |
| `state.state` | `"isIdel"→"Self-Checking"→"isIdel"` | 1 |
| `state.state` | `"isIdel"→"isDocked"→"isIdel"` | 10 |
| `state.state` | `"isIdel"→"isLifted"→"isIdel"` | 5 |
| `state.state` | `"isIdel"→"isMapping"→"isIdel"` | 2 |
| `state.state` | `"isIdel"→"isRunning"→"isIdel"` | 3 |
| `state.state` | `"isLifted"→"isIdel"→"isLifted"` | 5 |
| `state.state` | `"isLifted"→"isRunning"→"isLifted"` | 3 |
| `state.state` | `"isMapping"→"Error"→"isMapping"` | 4 |
| `state.state` | `"isMapping"→"isDocked"→"isMapping"` | 2 |
| `state.state` | `"isMapping"→"isRunning"→"isMapping"` | 1 |
| `state.state` | `"isPaused"→"isRunning"→"isPaused"` | 2 |
| `state.state` | `"isRunning"→"isDocked"→"isRunning"` | 1 |
| `state.state` | `"isRunning"→"isDocking"→"isRunning"` | 1 |
| `state.state` | `"isRunning"→"isIdel"→"isRunning"` | 1 |
| `state.state` | `"isRunning"→"isLifted"→"isRunning"` | 7 |
| `state.state` | `"isRunning"→"isPaused"→"isRunning"` | 4 |
| `location.vehicleState` | `1→2→1` | 14 |
| `location.vehicleState` | `1→6→1` | 1 |
| `location.vehicleState` | `1→8→1` | 3 |
| `location.vehicleState` | `2→1→2` | 14 |
| `location.vehicleState` | `2→3→2` | 79 |
| `location.vehicleState` | `2→6→2` | 1 |
| `location.vehicleState` | `3→5→3` | 1 |
| `location.vehicleState` | `3→6→3` | 1 |
| `location.vehicleState` | `4→3→4` | 3 |
| `location.vehicleState` | `4→5→4` | 2 |
| `location.vehicleState` | `5→3→5` | 3 |
| `location.vehicleState` | `5→4→5` | 2 |
| `location.vehicleState` | `5→6→5` | 2 |
| `location.vehicleState` | `8→1→8` | 2 |
| `location.type` | `1→2→1` | 25379 |
| `location.type` | `1→3→1` | 7110 |
| `location.type` | `1→4→1` | 2230 |
| `location.type` | `2→1→2` | 22415 |
| `location.type` | `2→3→2` | 1 |
| `location.type` | `3→1→3` | 5452 |
| `location.type` | `3→2→3` | 3 |
| `location.type` | `3→4→3` | 113 |
| `location.type` | `4→1→4` | 1474 |
| `location.type` | `4→2→4` | 3 |
| `location.type` | `4→3→4` | 892 |
| `location.action` | `-1→5→-1` | 5188 |
| `location.action` | `-1→8→-1` | 182 |
| `location.action` | `5→-1→5` | 5029 |
| `location.action` | `5→8→5` | 25 |
| `location.action` | `8→-1→8` | 13 |
| `location.action` | `8→5→8` | 15 |
| `location.currentMowBoundary` | `0→12→0` | 1 |
| `location.currentMowBoundary` | `0→58→0` | 1 |
| `location.currentMowBoundary` | `1→0→1` | 1 |
| `location.currentMowBoundary` | `12→0→12` | 1 |
| `location.currentMowBoundary` | `14→12→14` | 1 |
| `location.currentMowBoundary` | `14→17→14` | 2 |
| `location.currentMowBoundary` | `2→14→2` | 1 |
| `location.currentMowBoundary` | `26→18→26` | 1 |
| `location.currentMowBoundary` | `27→12→27` | 1 |
| `location.currentMowBoundary` | `28→0→28` | 1 |
| `location.currentMowBoundary` | `28→26→28` | 5 |
| `location.currentMowBoundary` | `58→0→58` | 1 |
| `location.partitionIds` | `[1,13,14,24]→[58]→[1,13,14,24]` | 1 |
| `location.partitionIds` | `[12]→[2,14,17,18,26,28]→[12]` | 2 |
| `location.partitionIds` | `[2,14,17,18,26,28]→[12]→[2,14,17,18,26,28]` | 3 |
| `location.partitionIds` | `[2,14,17,18,26,28]→[2,14,17,18,26,27,28]→[2,14,17,18,26,28]` | 1 |
