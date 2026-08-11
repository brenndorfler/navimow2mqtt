# Stabile zusätzliche Location-Felder

## Vertrag und Herkunft

Die folgenden Felder wurden in mehr als 1.300 Location-Payloads von zwei Geräten beobachtet und
werden als stabile lokale Rohwerte veröffentlicht. Stabil bedeutet hier Topic- und Typvertrag,
nicht bestätigte Segway-Semantik. Es gibt keine zusätzliche Cloud-Subscription und keine
Steuerfunktion.

| Upstream | Lokales Topic-Suffix | Lokaler Typ | Beobachtung und Grenze |
|---|---|---|---|
| `currentMowBoundary` | `current_mow_boundary` | Integer | 0–28 beobachtet; einzelne IDs benutzerspezifisch und unbekannt |
| `currentMowProgress` | `current_mow_progress` | Zahl | Rohwert 0–10.000; keine Prozentumrechnung oder Einheit |
| `partitionIds` | `partition_ids` | kompaktes JSON-Array aus Integern | Reihenfolge bleibt erhalten; IDs bleiben uninterpretiert |
| `mowingWeekArea` | `mowing_week_area` | Zahl | Gemähte Fläche in der vergangenen Woche; Einheit nicht ausreichend belegt |
| `subtotalArea` | `subtotal_area` | Zahl | Zuletzt gemähte Fläche; Einheit nicht ausreichend belegt |
| `action` | `action_raw` | Integer | -1, 5 und 8 beobachtet; keine Zustandszuordnung |
| `type` | `type_raw` | Integer | 1–4 beobachtet; keine Zustandszuordnung |

Die Daten deuten stark darauf hin, dass `currentMowBoundary` eine interne Flächen- oder
Boundary-ID ist. Diese Vermutung begründet keine Flächenbezeichnung. Fehlende oder ungültige
Teilfelder behalten den letzten gültigen Cachewert; es gibt kein künstliches `0` und kein
unbelegtes Löschsignal. Ältere Samples überschreiben keine neueren.

Die Bedeutungen von `mowingWeekArea`, `partitionIds` und `subtotalArea` wurden praktisch
beobachtet und verifiziert, sind aber keine offizielle Segway-Protokolldokumentation:

- `mowing_week_area`: gemähte Fläche in der vergangenen Woche.
- `partition_ids`: zu mähende Flächen bei einem manuellen Mähvorgang mit „Jetzt mähen“ und
  „Mähablauf anpassen“. Die Werte bleiben interne IDs ohne abgeleitete Flächennamen.
- `subtotal_area`: zuletzt gemähte Fläche.

Für die beiden Flächenwerte ist keine Einheit ausreichend belegt; der Vertrag veröffentlicht
deshalb ausschließlich den beobachteten Zahlenwert.

## MQTT-Topics

```text
navimow2mqtt/<device>/location/current_mow_boundary
navimow2mqtt/<device>/location/current_mow_progress
navimow2mqtt/<device>/location/partition_ids
navimow2mqtt/<device>/location/mowing_week_area
navimow2mqtt/<device>/location/subtotal_area
navimow2mqtt/<device>/location/action_raw
navimow2mqtt/<device>/location/type_raw
```

Diese Topics sind retained. `location/status` bleibt bei `schema_version: 1` und enthält dieselben
Felder additiv; bestehende Felder und Bedeutungen ändern sich nicht.

## Boundary-Übergangsereignis

```text
navimow2mqtt/<device>/location/boundary_transition
```

Das Topic ist nicht retained. Die Bridge erzeugt es lokal nur bei zwei aufeinanderfolgenden,
geordnet empfangenen, gültigen und unterschiedlichen Boundary-Werten. Der erste Wert,
Wiederholungen, ungültige Werte und ältere Events erzeugen kein Ereignis.

```json
{
  "schema_version": 1,
  "from": 14,
  "to": 17,
  "updated_at": "2026-08-09T12:00:00Z",
  "source": "cloud_mqtt"
}
```

Das Ereignis beschreibt ausschließlich eine beobachtete Wertänderung. Es behauptet weder
Kausalität noch Aufgabe, Fläche oder Bedeutung der IDs.
