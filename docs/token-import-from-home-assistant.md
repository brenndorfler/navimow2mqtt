# Token aus Home Assistant übernehmen

## Beleglage und Grenzen

NavimowHA speichert das von Home Assistant gelieferte `data["token"]` in seinem Config Entry
(`references/NavimowHA/custom_components/navimow/config_flow.py`, Commit
`2331841f1fbb5b28440228426469d2ceab0cbb28`). Die Referenz belegt weder einen öffentlichen
Exportbefehl noch ein stabiles Dateiformat der Home-Assistant-internen Speicherung. Dieses
Projekt greift deshalb nicht automatisch auf Home-Assistant-Dateien zu und dokumentiert keine
geratenen internen Pfade oder JSON-Strukturen.

Für den aktuellen Bridgebetrieb kann ein rechtmäßig aus der eigenen Home-Assistant-Instanz
bezogener Access-Token als `NAVIMOW_ACCESS_TOKEN` gesetzt werden. Er darf nicht in
`compose.yaml`, Shell-History, Tickets oder Logs kopiert werden; vorzuziehen ist eine lokale,
nicht versionierte `.env` mit restriktiven Dateirechten. Die Bridge unterstützt gegenwärtig
keinen automatischen Refresh dieses externen Env-Tokens, weil Refresh-Token und Ablaufmetadaten
an dieser Quelle fehlen und ein Env-Token niemals in eine Datei geschrieben wird.

Alternativ erzeugt `navimow-auth login` eine eigene private Tokendatei. Diese Datei ist kein
Home-Assistant-Exportformat. Die Bridge liest sie automatisch nach folgender Priorität:
`NAVIMOW_ACCESS_TOKEN`, explizites `NAVIMOW_TOKEN_FILE`, danach
`~/.config/navimow2mqtt/token.json`. Im Fake-Modus wird keine dieser Quellen gelesen. Die Datei
enthält `source=oauth_browser`, `obtained_at`, `redirect_uri`, den Access-Token und nur tatsächlich
empfangene optionale Tokenfelder. Sie wird atomisch mit Verzeichnisrechten `0700` und
Dateirechten `0600` geschrieben; Symlinks und unbeabsichtigtes Überschreiben werden abgelehnt.
Ein vorhandener Refresh-Token wird verwendet, sobald `expires_at` beziehungsweise
`obtained_at + expires_in` die konfigurierte Sicherheitsmarge erreicht. Liefert der Server keinen
neuen Refresh-Token, bleibt der alte erhalten; ein gelieferter neuer Wert ersetzt ihn atomisch.

## Sicherheitsregeln

- Das Tool verarbeitet keinen Navimow-Benutzernamen und kein Passwort; diese werden nur im
  Segway-Browserfenster eingegeben.
- Tokeninhalte niemals zur Fehlersuche veröffentlichen. `--debug-oauth` redigiert sie bewusst.
- Die festen FRA-Endpunkte stammen aus NavimowHA; ihre allgemeine regionale Gültigkeit ist
  nicht belegt.
- Ob Segway die lokale Redirect-URI akzeptiert, ist noch unbestätigt. Ein fehlgeschlagener Flow
  darf nicht durch erfundene Endpunkte, Scopes oder alternative Payloads umgangen werden.
