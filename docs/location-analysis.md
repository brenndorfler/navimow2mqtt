# Analyse des beobachteten Location-Kanals

## Quelle und Abgrenzung

Analysiert wurde das öffentliche Community-Repository
[`TA2k/ioBroker.navimow`](https://github.com/TA2k/ioBroker.navimow) am Commit
`b9d781b0cd026cf9807ef19975f4d96b09c2341b`. Es ist eine zusätzliche
Beobachtungsquelle, keine offizielle Segway-Spezifikation. Der Location-Kanal gehört nicht zu den
drei in NavimowHA beziehungsweise `navimow-sdk` belegten Subscriptions.

## Subscription und Verarbeitung

`main.js::connectMqtt()` nimmt
`/downlink/vehicle/<device-id>/realtimeDate/location` in die Topicliste auf. Das Projekt abonniert
daneben einen Wildcard-Topic; navimow2mqtt übernimmt diesen nicht. In
`main.js::handleMqttMessage()` wird Location-JSON verarbeitet. Arrays werden als mehrere Punkte
behandelt und anschließend für die generische ioBroker-Abbildung auf den letzten Eintrag reduziert.
Ein Live-Test von navimow2mqtt hat inzwischen bestätigt, dass der Kanal tatsächlich JSON-Arrays
liefert. Diese Beobachtung belegt die Payloadform, aber keine darüber hinausgehende Feldsemantik.

## Live beobachtetes i210-LiDAR-Pro-Format

Mindestens beim i210 LiDAR Pro wurden `postureX`, `postureY` und `postureTheta` als numerische
Strings beobachtet, beispielsweise `"0.504"`, `"-1.151"` und `"-1.678"`. Das Feld `time` wurde als
Unix-Epoch-Zeit in Millisekunden beobachtet (`1786108300460`). Diese konkreten Darstellungsformen
sind damit live belegt und werden sicher normalisiert.

Im selben Sample wurden `type=1` und `vehicleState=4` beobachtet. Für beide Zahlen ist keine
Semantik belegt. Beide bleiben öffentlich ausschließlich uninterpretierte Rohfelder. Insbesondere
wird aus den Werten kein Zustand abgeleitet.

Tatsächlich feldbezogen gelesen werden:

- `postureX` und `postureY`: mit `parseFloat()` in eine Positionshistorie übernommen und für eine
  lokale Karte verwendet. README und `lib/descriptions.json` bezeichnen sie als Position in Metern.
  Es sind lokale/relative Koordinaten, ausdrücklich keine GPS-Koordinaten.
- `mowingPercentage`: numerisch auf `0` geprüft, um eine neue Kartenhistorie zu beginnen. Die
  README beschreibt das Feld als Mähfortschritt.
- `postureTheta`: wird vom generischen JSON-Mapper durchgereicht;
  `lib/descriptions.json` bezeichnet es als Rotationswinkel in Radiant. Winkel beziehungsweise
  Ausrichtung ist damit aus der Community-Verwendung ableitbar; eine Protokollspezifikation fehlt.

In der Community-Referenz werden `vehicleState` und `time` im Location-Zweig nicht feldbezogen
ausgewertet, sondern nur generisch als ioBroker-Werte angelegt. Die README nennt `vehicleState` einen numerischen,
undokumentierten Fahrzeugzustands-Code und warnt vor einer Übersetzung. navimow2mqtt bewahrt ihn
daher ausschließlich als Rohwert. Die Millisekundenform von `time` ist inzwischen live beobachtet;
Verbindlichkeit über andere Modelle und Firmwarestände hinweg ist weiterhin nicht belegt.

## Unsicherheiten

Payloadschema, Pflichtfelder, Einheiten jenseits der Community-Beschreibungen, Winkelbereich,
weitere Zeitformate und die Semantik numerischer `vehicleState`-/`type`-Werte sind nicht sicher
interpretierbar.
`postureX`/`postureY` dürfen nicht als Breiten-/Längengrad behandelt werden. Diese Erweiterung
rekonstruiert keine Karte und erzeugt keine Zustandszuordnung aus `vehicleState`.

Ein Location-Payload darf ein einzelnes Objekt oder ein Array von Objekten sein. Nicht-Objekte in
einem Array sind keine interpretierbaren Samples und werden einzeln ignoriert. Die Arrayreihenfolge
wird beibehalten; der letzte gültige Punkt bestimmt den aktuellen Snapshot. Das vollständige Array
bleibt im optionalen RAW-Recorder erhalten.

Der inzwischen deutlich größere lokale Recorderbestand belegt außerdem `currentMowBoundary`,
`currentMowProgress`, `partitionIds`, `action`, `type`, `mowingWeekArea` und `subtotalArea`
typstabil auf zwei Geräten. Sie werden
deshalb als stabile lokale Rohwerte veröffentlicht. Das ist eine Entscheidung des lokalen
MQTT-Vertrags und keine Bestätigung ihrer Segway-Semantik. Ein `boundary_transition` wird lokal
ausschließlich aus zwei geordnet empfangenen, unterschiedlichen gültigen Boundary-Werten gebildet.

Durch praktische Beobachtung verifiziert, aber nicht als offizielle Segway-Semantik belegt, sind
`mowingWeekArea` als gemähte Fläche in der vergangenen Woche, `subtotalArea` als zuletzt gemähte
Fläche und `partitionIds` als zu mähende Flächen bei einem manuellen Vorgang mit „Jetzt mähen“ und
„Mähablauf anpassen“. Die IDs bleiben interne Flächenkennungen; für die beiden Flächenwerte ist
keine Einheit ausreichend belegt.
