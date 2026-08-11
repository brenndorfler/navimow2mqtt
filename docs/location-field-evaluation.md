# Bewertung zusätzlicher Location-Felder

## Datengrundlage und Methode

Stand: 2026-08-07. Ausgewertet wurden ausschließlich 2.629 vorhandene Dateien aus `data/raw-mqtt/`: 2.046 Location-Samples und 583 State-Payloads von zwei Geräten im Zeitraum 07:59:21–21:33:27 UTC. Feldwechsel sind Änderungen zwischen zwei aufeinanderfolgenden Beobachtungen desselben Feldes und Geräts. „Gemeinsam“ bedeutet ausschließlich: Wechsel innerhalb von ±5 Sekunden. Das ist eine zeitliche Korrelation, keine Aussage über Kausalität oder Bedeutung. Lückenhafte Felder werden nur zwischen ihren tatsächlich vorhandenen Werten verglichen.

## Feldstatistik

| Feld | Typ | Beobachtungen / Geräte | Werte | Wechselrate | Typische Häufigkeit |
|---|---|---:|---|---:|---|
| `action` | Integer | 62 / 1 | `-1`, `5`, `8` | 21/61 (34,4 %) | Beobachtung median 22,0 s; Wechsel median 76,9 s |
| `subAction` | Integer | 22 / 1 | nur `6` | 0/21 | Beobachtung median 19,9 s |
| `type` | Integer | 2.046 / 2 | `1`–`4` | 423/2.044 (20,7 %) | Beobachtung median 2,0 s; Wechsel median 17,1 s |
| `currentMowBoundary` | Integer | 62 / 1 | `14`, `17` | 2/61 (3,3 %) | Beobachtung median 22,0 s; zwei Wechsel in 9,3 min |
| `currentMowProgress` | Integer | 62 / 1 | 109–4.820, 62 Werte | 61/61 (100 %) | Wechsel median 22,3 s; kontinuierlich wirkend |
| `mowingWeekArea` | numerischer String | 62 / 1 | 2.684,97–2.735,88, 62 Werte | 61/61 (100 %) | Wechsel median 22,3 s; kontinuierlich wirkend |
| `subtotalArea` | numerischer String | 62 / 1 | 0,84–43,0, 62 Werte | 61/61 (100 %) | Wechsel median 22,3 s; kontinuierlich wirkend |
| `partitionIds` | Array von Integern | 17 / 1 | immer `[14]` | 0/16 | Beobachtung median 310,8 s |
| `mapWorkPosition` | String | 62 / 1 | 62 verschiedene, je 128 Zeichen | 61/61 (100 %) | Wechsel median 22,3 s; opakes Format |
| `mowStartType` | Integer | 62 / 1 | nur `1` | 0/61 | Beobachtung median 22,0 s |
| `taskDelay` | Boolean | 34 / 1 | nur `false` | 0/33 | Beobachtung median 92,0 s |

„Enum“ ist für `action`, `subAction`, `type`, `currentMowBoundary` und `mowStartType` nur eine strukturelle Kandidatur. Den Zahlen wird keine Semantik zugeordnet. `taskDelay` ist boolesch. Progress-/Flächenfelder und `mapWorkPosition` ändern sich bei jeder Beobachtung und sind keine Enum-Kandidaten.

## Gemeinsame Änderungen

| Feld | Feldwechsel | mit `raw_state` | mit `vehicleState` | mit `mowingPercentage` | mit Boundary |
|---|---:|---:|---:|---:|---:|
| `action` | 21 | 3 | 3 | 18 | 1 |
| `subAction` | 0 | 0 | 0 | 0 | 0 |
| `type` | 423 | 115 | 112 | 124 | 4 |
| `currentMowBoundary` | 2 | 0 | 0 | 2 | 2 |
| `currentMowProgress` | 61 | 5 | 5 | 54 | 2 |
| `mowingWeekArea` | 61 | 5 | 5 | 54 | 2 |
| `subtotalArea` | 61 | 5 | 5 | 54 | 2 |
| `partitionIds` | 0 | 0 | 0 | 0 | 0 |
| `mapWorkPosition` | 61 | 5 | 5 | 54 | 2 |
| `mowStartType` | 0 | 0 | 0 | 0 | 0 |
| `taskDelay` | 0 | 0 | 0 | 0 | 0 |

Die starke gemeinsame Änderung von Progress-, Flächen- und Positionsfeldern ist auch dadurch bedingt, dass sie zusammen in denselben 62 Payloads vorkommen. Sie belegt keine gemeinsame Einheit.

`currentMowBoundary` blieb zunächst 48 Beobachtungen beziehungsweise mindestens 6 h 17 min bei `14`, wechselte für drei Beobachtungen und 9 min 19 s auf `17` und danach für die restlichen 11 Beobachtungen wieder auf `14`. Bei `14→17` wechselten gleichzeitig `mowingPercentage` von 48 auf 2, `currentMowProgress` von 4.820 auf 234 und `action` von 5 auf -1. Bei `17→14` wechselten `mowingPercentage` von 4 auf 33 und der Progress von 462 auf 3.330. Beide Male lag im selben Payload `type=2`; rundherum wurden `1→2→1` beziehungsweise `4→2→1` beobachtet. `vehicleState` und `partitionIds` fehlten in diesen Payloads.

`partitionIds` enthielt 17-mal exakt `[14]`: keine mehreren Einträge, keine andere Reihenfolge. Es kam nie im selben Payload wie `currentMowBoundary` vor; Identität zwischen beiden Feldern ist daher nicht belegt.

`subAction` trat 22-mal ausschließlich als Kombination `action=8, subAction=6` auf. Andere `action`-Werte kamen ohne `subAction` vor. Damit ist eine feste Abhängigkeit für andere Werte weder bestätigt noch widerlegt.

## Übergangsbeobachtungen

Für `action` wurden `-1→5` zehnmal, `5→-1` zehnmal und `8→-1` einmal beobachtet. Innerhalb der folgenden fünf Sekunden lagen unter anderem `isRunning→isPaused` (einmal), `isDocked→isDocking` (einmal) und `isRunning→isDocking` (einmal); zu selten für eine Zuordnung. `type` wechselte häufig zwischen `1` und kurzlebigen Werten `2`, `3` oder `4`. Vor State-Wechseln wurden mehrere unterschiedliche Pfade beobachtet, darunter `1→4` vor `isDocked→isRunning` (neunmal) und vor `isRunning→isDocking` (achtmal). Derselbe `type`-Übergang geht damit verschiedenen öffentlichen Zuständen voraus. Details aller tatsächlich beobachteten Kanten stehen in [location-state-machine.md](location-state-machine.md).

## Veröffentlichungsbewertung

| Feld | Stabil | Sinnvoll für MQTT | Interpretation möglich? | Bewertung |
|---|---|---|---|---|
| `type` | Typ und Wertebereich über 2 Geräte stabil | als ausdrücklich roher Diagnosewert | nein | 🟢 veröffentlichen |
| `currentMowBoundary` | typstabil, aber nur 62 Werte/1 Gerät | wahrscheinlich nutzbarer Aufgabenbezug | nur aus Name ableitbar | 🟡 weiter beobachten |
| `currentMowProgress` | typstabil, kontinuierlich | wahrscheinlich nutzbar | Einheit/Skala unbekannt | 🟡 weiter beobachten |
| `action` | typstabil, 3 Werte | möglicherweise diagnostisch | nein | 🟡 weiter beobachten |
| `subAction` | nur eine Kombination | derzeit geringer Zusatznutzen | nein | 🟡 weiter beobachten |
| `mowingWeekArea` | konsistenter numerischer String | möglicherweise nutzbar | Einheit/Reset unbekannt | 🟡 weiter beobachten |
| `subtotalArea` | konsistenter numerischer String | möglicherweise nutzbar | Einheit/Reset unbekannt | 🟡 weiter beobachten |
| `partitionIds` | nur `[14]` beobachtet | potenziell nutzbar | Beziehung zur Boundary unbelegt | 🟡 weiter beobachten |
| `mowStartType` | konstant `1` | derzeit kein nachgewiesener Nutzen | nein | 🔴 vorerst intern |
| `taskDelay` | konstant `false` | derzeit kein nachgewiesener Nutzen | nein | 🔴 vorerst intern |
| `mapWorkPosition` | Länge stabil, Inhalt hochdynamisch | nicht ohne Formatspezifikation | nein | 🔴 vorerst intern |

## Empfohlener MQTT-Vertrag

Auf Basis dieses Bestands ist nur ein zusätzliches, bewusst uninterpretiertes Topic ausreichend breit beobachtet:

```text
navimow2mqtt/<device>/location/type_raw
```

Es sollte retained und nur bei gültigem Integer publiziert werden. Der Name `_raw` verhindert eine unbelegte semantische Zusage. Die übrigen Felder sollten zunächst im Recorder und Discovery-Bericht bleiben. Als nächste Kandidaten gelten `currentMowBoundary`, `currentMowProgress`, `action` und die beiden Flächenfelder, sobald mehrere Geräte, Aufgabenstarts, Grenzwechsel und mögliche Reset-Situationen beobachtet wurden. Diese Empfehlung ist Dokumentation; sie ändert den bestehenden MQTT-Vertrag nicht.
