# Beobachtete Location-Zustandsgraphen

## Grundlage

Die Graphen wurden offline aus 2.046 Location-Samples in `data/raw-mqtt/` erzeugt. Eine Kante entsteht nur, wenn zwei aufeinanderfolgende Beobachtungen desselben Feldes und Geräts unterschiedliche Werte enthalten. Die Zahl an einer Kante ist ihre beobachtete Häufigkeit. Fehlende Zwischenwerte können bei den nur sporadisch gelieferten Feldern nicht ausgeschlossen werden. Zahlenwerte bleiben absichtlich uninterpretiert.

## `vehicleState`

```mermaid
stateDiagram-v2
    1 --> 4: 6
    2 --> 1: 7
    2 --> 3: 8
    2 --> 4: 3
    2 --> 5: 2
    3 --> 2: 8
    3 --> 4: 1
    3 --> 5: 14
    4 --> 3: 3
    4 --> 5: 9
    5 --> 2: 12
    5 --> 3: 11
    5 --> 4: 1
    5 --> 6: 4
    6 --> 3: 1
    6 --> 5: 3
```

1.816 Beobachtungen von zwei Geräten: `1` 112-mal, `2` 44-mal, `3` 205-mal, `4` 830-mal, `5` 614-mal und `6` 11-mal. Insgesamt wurden 93 Wechsel beobachtet. Der Graph belegt keine Bedeutung der Zustände.

## `type`

```mermaid
stateDiagram-v2
    1 --> 2: 61
    1 --> 3: 117
    1 --> 4: 28
    2 --> 1: 62
    3 --> 1: 118
    3 --> 4: 4
    4 --> 1: 26
    4 --> 2: 1
    4 --> 3: 6
```

2.046 Beobachtungen von zwei Geräten: `1` 1.816-mal, `2` 62-mal, `3` 134-mal und `4` 34-mal. Die häufigen Rückkehrkanten zu `1` zeigen nur das beobachtete Ablaufmuster. Sie belegen weder einen Grundzustand noch Eventtypen.

In den überlappend gezählten Dreierfolgen trat `1→3→1` 108-mal, `1→2→1` 61-mal und `1→4→1` 21-mal auf. Eine weitergehende Sequenzklassifikation wäre ohne gesicherte Payload-Semantik irreführend. Vor Wechseln des öffentlichen `raw_state` kamen unterschiedliche `type`-Pfade vor. Besonders sichtbar waren `1→4` vor `isDocked→isRunning` neunmal und vor `isRunning→isDocking` achtmal. Das spricht gegen eine direkte Eins-zu-eins-Zuordnung.

## `action`

```mermaid
stateDiagram-v2
    state "-1" as Aneg
    state "5" as A5
    state "8" as A8
    Aneg --> A5: 10
    A5 --> Aneg: 10
    A8 --> Aneg: 1
```

62 Beobachtungen eines Geräts: `-1` 19-mal, `5` 21-mal und `8` 22-mal. `action=8` kam in allen 22 Fällen gemeinsam mit `subAction=6` vor. Die drei innerhalb von fünf Sekunden folgenden `raw_state`-Wechsel waren jeweils verschieden; daraus ist keine Zustandsbedeutung ableitbar.

## `subAction`

```mermaid
stateDiagram-v2
    state "6 (22 Beobachtungen)" as S6
```

Es wurde nur der Wert `6` beobachtet, stets zusammen mit `action=8`. Daher existiert keine reale Übergangskante. Ein Übergang zu einem fehlenden Feld wird nicht als Zustandswechsel gezählt.

## Grenzen der Korrelation

Zeitliche Nähe wurde mit einem Fenster von ±5 Sekunden untersucht. Von 423 `type`-Wechseln lagen 115 nahe einem `raw_state`-Wechsel und 112 nahe einem `vehicleState`-Wechsel. Bei `action` waren es jeweils 3 von 21. Diese Zahlen beschreiben Gleichzeitigkeit im Recorderbestand, nicht Richtung, Ursache oder Protokollsemantik.
