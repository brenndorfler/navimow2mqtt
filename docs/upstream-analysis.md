# Upstream-Analyse

## Umfang und Beleglage

Analysiert wurden ausschließlich die lokalen Checkouts:

- `references/NavimowHA` (`2331841f1fbb5b28440228426469d2ceab0cbb28`)
- `references/navimow-sdk` (`6596aa0a65dcf05ed248da87c36975f2ea236ab8`)

Es erfolgten keine Cloud-Aufrufe. Pfade und Feldnamen werden nur genannt, wenn sie im Quellcode vorkommen. **Undokumentiert** bezeichnet Verhalten, das die Repositories nicht belegen; Kommentare gelten nicht als Protokollnachweis.

## Startablauf von NavimowHA

### 1. Benutzeranmeldung

`custom_components/navimow/__init__.py::async_setup()` registriert `NavimowOAuth2Implementation`. Der Config Flow registriert dieselbe Implementierung erneut und überlässt Browser-Weiterleitung und Austausch des Autorisierungscodes Home Assistants `AbstractOAuth2FlowHandler` (`config_flow.py::NavimowOAuth2FlowHandler.async_step_user()`, `async_step_oauth2_authorize()`, `async_oauth_create_entry()`).

`auth.py::NavimowOAuth2Implementation` erweitert `LocalOAuth2Implementation`. Der Konstruktor übergibt Autorisierungs-URL, Token-URL, Client-ID und Client-Secret aus `const.py`; das konkrete Secret wird hier absichtlich nicht wiedergegeben. `async_generate_authorize_url()` behält das Verhalten der Basisklasse bei und ergänzt `channel=homeassistant`. Home Assistant übergibt `data["token"]` an `async_oauth_create_entry()`, das die Daten im Config Entry speichert. Bei einer erneuten Anmeldung werden neue und vorhandene Daten zusammengeführt und der Entry neu geladen.

Die Repositories zeigen weder die erzeugte Redirect-URI noch Scopes, PKCE-Verhalten, Request-Body des Tokenaustauschs oder die vollständige Tokenantwort. Diese Details dürfen nicht hergeleitet werden.

### 2. Access- und Refresh-Token

Beim Setup erzeugt `__init__.py::async_setup_entry()` eine `OAuth2Session`. Für verschiedene HA-Versionen versucht der Code nacheinander `async_get_valid_token()`, `async_ensure_token_valid()` plus `.token`, `async_get_access_token()` und zuletzt den im Config Entry gespeicherten Token. Ein nicht leerer `access_token` ist zwingend.

`mower_sdk.api.MowerAPI` hält diesen Token im Speicher. `_get_auth_headers()` erzeugt `Authorization: Bearer <token>`; `_async_request()` ergänzt eine UUID als `requestId`. `set_token()` ersetzt den Token. Ein fehlender Token führt zu `MowerAPIError(status_code=401, error_code="TOKEN_EXPIRED")` (`mower_sdk/api.py::MowerAPI`). Das SDK beschafft oder persistiert OAuth-Tokens nicht; laut README muss der Aufrufer einen Token liefern.

Home Assistant verwaltet den Refresh. `auth.py::NavimowOAuth2Implementation._async_refresh_token()` verlangt einen `refresh_token`; fehlt er, wird `ConfigEntryAuthFailed` ausgelöst. Andernfalls delegiert die Methode an die HA-Basisklasse. Eindeutig wirkende Authentifizierungsfehler werden in eine erneute Anmeldung überführt, andere Fehler als möglicherweise transient weitergereicht. Ein Kommentar nennt etwa ein bis zwei Tage Tokenlaufzeit. Das ist **undokumentiertes Verhalten**, kein durch Request-/Response-Code belegter Wert.

Jeder Coordinator-Zyklus ruft `coordinator.py::NavimowCoordinator._async_ensure_valid_token()` auf und überträgt den aktuellen Access-Token in `MowerAPI`. Bei einem transienten Refresh-Fehler wird ein gecachter Token weiterverwendet, sofern vorhanden. Auch `lawn_mower.py::NavimowLawnMower._async_send_command()` validiert den Token vor Befehlen.

### 3. API-Host und Region

Es existiert keine dynamische Regionsauswahl. `const.py` enthält feste FRA-Hosts für Autorisierung, Tokenaustausch und REST. `config_flow.py::async_oauth_create_entry()` speichert die REST-Basis-URL; `async_setup_entry()` übergibt sie an `MowerAPI`, wobei ein bereits gespeicherter Wert den Standard überschreiben kann. Eine Regionenliste, Ländererkennung, Redirect-Auswertung oder Endpoint-Discovery existiert nicht. Es ist nicht belegt, dass die FRA-Hosts für jedes Konto gelten.

### 4. Mähererkennung

`__init__.py::async_setup_entry()` ruft `MowerAPI.async_get_devices()` auf. Die Methode führt laut `mower_sdk/api.py` `GET /openapi/smarthome/authList` aus, verlangt `code == 1`, liest `data.payload.devices` und konvertiert jedes Element mit `models.py::Device.from_dict()`.

`Device.from_dict()` liest `id`, `name`, `model`, `firmware_version`, `serial_number`, `mac_address`, `online` und `extra`. Für `product_key`, `device_name` und `iot_id` werden camelCase und snake_case akzeptiert; `device_name` fällt auf `name`, `iot_id` auf `id` zurück. Fehlende Werte werden zu Leerstrings, `False` oder `None`. NavimowHA erzeugt je `device.id` einen `NavimowCoordinator`; eine leere Geräteliste erzeugt nur eine Warnung.

### 5. Konstruktion des SDK-Clients

NavimowHA verwendet nicht den `MowerClient` aus dem README. Es erstellt `MowerAPI` direkt, holt MQTT-Daten über `MowerAPI.async_get_mqtt_user_info()` und baut anschließend in einem Executor `mower_sdk.sdk.NavimowSDK` (`__init__.py::_create_sdk()`). Übergeben werden Broker, Port, Benutzername, Passwort, WebSocket-Pfad, Bearer-Header, HA-Event-Loop, erkannte `Device`-Objekte, Keepalive 2400 Sekunden sowie Reconnect-Grenzen 1–60 Sekunden. `_create_sdk()` ruft unmittelbar `sdk.connect()` auf.

### 6. Segway-MQTT-Verbindung

`MowerAPI.async_get_mqtt_user_info()` führt `GET /openapi/mqtt/userInfo/get/v2` aus, verlangt `code == 1` und liefert `data`. `async_setup_entry()` liest ausschließlich `mqttHost`, `mqttUrl`, `userName` und `pwdInfo`. Ist `mqttUrl` eine `ws`-/`wss`-URL, werden Host, optionaler Port sowie Pfad und Query zerlegt; andernfalls führt ein vorhandener WebSocket-Pfad zu Port 443. Der OAuth-Bearer-Header wird nur bei WebSocket-Nutzung gesetzt.

`mower_sdk/mqtt.py::NavimowMQTT.__init__()` erzeugt einen Paho-Client mit Transport `websockets`, sofern ein Pfad existiert, sonst `tcp`. Benutzername/Passwort, WebSocket-Header, TLS bei WebSocket oder `wss`-Broker, Reconnect-Verzögerungen und eine zufällige Client-ID der Form `web_<username-or-unknown>_<random>` werden konfiguriert. `connect_async()` startet Pahos Netzwerk-Loop.

Nach erfolgreicher Verbindung ruft `_on_connect()` die Methode `subscribe_all()` auf. Für jede erkannte `Device.id` werden mit Pahos Standard-QoS genau diese Topics abonniert:

```text
/downlink/vehicle/<device-id>/realtimeDate/state
/downlink/vehicle/<device-id>/realtimeDate/event
/downlink/vehicle/<device-id>/realtimeDate/attributes
```

Ohne IDs verwendet das SDK `+` an der Geräteposition. Last Will, Retain, Clean Session und Session Expiry werden für die Cloud-Verbindung nicht konfiguriert.

### 7. Registrierung der Status-Callbacks

`NavimowSDK.__init__()` setzt `NavimowMQTT.on_message` auf `_on_mqtt_message()`. Paho ruft `NavimowMQTT._on_message()` im Netzwerkthread auf. Die Methode prüft das fünfteilige Downlink-Topic, dekodiert nach Möglichkeit JSON, ergänzt `device_id` aus dem Topic und plant die SDK-Coroutine threadsicher im konfigurierten Loop ein.

`NavimowSDK._on_mqtt_message()` verwirft ungültiges JSON und Nicht-Objekte, wertet den letzten Topicteil aus, erzeugt `DeviceStateMessage`, `DeviceEventMessage` oder `DeviceAttributesMessage`, cached State und Attributes und ruft synchrone Callbacks auf. Öffentliche Registrierungen sind `on_state()`, `on_event()` und `on_attributes()`.

Jeder `NavimowCoordinator.async_setup()` registriert `_handle_state` und `_handle_attributes`; NavimowHA registriert keinen Event-Callback. Die Handler filtern nach `device.id`, merken die MQTT-Aktualität und planen HA-Updates im HA-Loop (`coordinator.py::NavimowCoordinator`).

### 8. Initialer Statusabruf

Weder SDK-Konstruktion noch Geräteerkennung liefern den aktuellen Zustand. Nach Registrierung der Callbacks ruft `async_setup_entry()` `coordinator.async_config_entry_first_refresh()` auf. Dadurch läuft `NavimowCoordinator._async_update_data()`:

1. OAuth-Token prüfen/erneuern;
2. bereits im SDK gecachte State-/Attribute-Daten lesen;
3. MQTT als veraltet betrachten, wenn kein Updatezeitpunkt existiert oder er älter als 300 Sekunden ist;
4. sofern innerhalb von 3600 Sekunden kein HTTP-Fallback lief, `MowerAPI.async_get_device_status(device.id)` ausführen.

Die API sendet `{"devices":[{"id": device_id}]}` an `/openapi/smarthome/getVehicleStatus`, liest `data.payload.devices` und erzeugt `DeviceStatus` mittels `from_dict()`. Der Coordinator wandelt dies in `DeviceStateMessage` um. Ohne vorher eingetroffenen MQTT-Callback nutzt der erste Refresh daher normalerweise HTTP. Ein fehlgeschlagener Fallback wird protokolliert und muss das Setup nicht abbrechen.

### 9. Reconnect und Credential-Refresh

Paho verwendet einen Reconnect-Delay von 1–60 Sekunden und 2400 Sekunden Keepalive (`NavimowMQTT`). NavimowHA ersetzt SDK-Verbindungs-Callbacks in `__init__.py::_attach_mqtt_debug_hooks()`. Nach einem Disconnect serialisiert ein `asyncio.Lock` die Arbeit und `_async_refresh_mqtt_credentials()` wird aufgerufen, sofern kein Unload läuft.

Die Methode fordert zuerst einen gültigen OAuth-Token an, aktualisiert `MowerAPI`, holt neue MQTT-Daten und ruft `NavimowSDK.update_mqtt_credentials()` in einem Executor auf. `NavimowMQTT.update_credentials()` merkt geänderte Credentials bei aktiver Verbindung lediglich für den nächsten Connect. Ist der Client getrennt, werden alter Client und Loop beendet, ein neuer Paho-Client aufgebaut und die Verbindung gestartet. `async_unload_entry()` setzt vor `sdk.disconnect()` ein Unload-Flag, damit der absichtliche Disconnect keinen Refresh auslöst.

Kommentare behaupten, MQTT-Benutzername/-Passwort seien an den OAuth-Zustand gekoppelt und veraltete Werte könnten `CODE_OAUTH_INFO_ILLEGAL` erzeugen. Dies ist **undokumentiert**: Schema, Ablaufzeit und formale Fehlerdefinition fehlen. Für einen fehlgeschlagenen REST-Credential-Refresh existiert keine eigene Retry-Schleife; der Callback protokolliert und kehrt zurück.

### 10. Normalisierung von State und Batterie

Die Normalisierung liegt in `mower_sdk/models.py`:

- `_normalize_state_value()` liest `state`, ersatzweise `status` oder `vehicleState`. Belegte Zuordnungen sind unter anderem `isDocked → docked`, `isIdel`/`isIdle → idle`, `isMapping`/`isRunning → mowing`, `isPaused → paused`, `isDocking → returning`, mehrere Fehlerzustände zu `error`, Softwareupdate zu `paused`, Selbsttest zu `idle` und Offline zu `unknown`. Unbekannte Strings bleiben in `DeviceStateMessage` erhalten; `DeviceStatus` wandelt Werte außerhalb `MowerStatus` in `UNKNOWN` um.
- `_extract_battery_value()` konvertiert zuerst `battery` zu `int`. Sonst wird `capacityRemaining[]` nach `unit == "PERCENTAGE"` durchsucht und `rawValue` konvertiert. Danach folgen das erste Listenelement und schließlich `0` als Fallback.
- `DeviceStateMessage.from_dict()` speichert einen geänderten Rohstatus in `metrics["raw_state"]`. `DeviceStatus.from_dict()` übernimmt ausgewählte Rohfelder in `extra`.

Der Batterie-Fallback `0` unterscheidet „unbekannt“ nicht von echten 0 %. Wertebereichsprüfung oder Clamping fehlen.

## Öffentliche Schnittstelle von navimow-sdk

### Primäre Clients

| Klasse | Erforderliche Konstruktorargumente | Öffentliche Funktion |
|---|---|---|
| `MowerAPI` | `aiohttp.ClientSession`, Token, Basis-URL | `set_token`; asynchrone Geräte-, MQTT-Info-, Status-, Batch-, Command- und Resultatmethoden; synchrone Wrapper für Geräte, MQTT-Info, Einzelstatus, Commands und Resultate |
| `MowerClient` | Session und Token; URL/Broker haben leere bzw. generische Defaults | Aggregiert `MowerAPI` und das ältere `MowerMQTT`; Tokenupdate; synchrone/asynchrone Discovery, Subscription, Start, Pause, Dock, Resume und Status; MQTT-Statuscache |
| `NavimowSDK` | Broker und Port; Benutzername/Passwort optional | von NavimowHA verwendete MQTT-Fassade; Connect/Disconnect, Credentialupdate, Callbacks, State-/Attribute-Cache, Verbindungsstatus und MQTT-Steuerhelfer |
| `Navimow` | `MowerClient` | aktualisiert MQTT-Info, erstellt `NavimowCloud` und verwaltet `NavimowCloudDevice` |

`MowerClient` bietet weitgehend synchrone/asynchrone Paare für `discover_devices`, `subscribe_device_updates`, Start/Pause/Dock/Resume und Status. Synchrone Wrapper verwenden teilweise `asyncio.run()` und funktionieren daher nicht in einem bereits laufenden Event-Loop. `MowerAPI` hat keinen benannten synchronen Batch-Status-Wrapper; `MowerClient.get_device_statuses()` ergänzt ihn.

`NavimowSDK` ist öffentlich nicht asynchron: Lifecycle und Callbackregistrierung sind synchron, eingehende MQTT-Arbeit wird intern in einen asyncio-Loop eingeplant. Callbacks für `on_state`, `on_event` und `on_attributes` müssen synchron sein. `MowerMQTT.async_subscribe_device()` wartet bis zum Disconnect und ist damit eine langlebige Coroutine.

### Unterstützende Klassen und Callbacks

- MQTT: `MowerMQTT` (ältere Status-/Event-Abstraktion) und `NavimowMQTT` (von NavimowHA verwendete Downlink-Abstraktion).
- Cloud/Geräte: `NavimowCloud`, `NavimowCloudDevice`, `StateManager`; `NavimowDeviceManager` ist namentlich öffentlich, aber nicht aus dem Paket-Root exportiert.
- Events: `Event` und `DataEvent`; nur `DataEvent` wird am Paket-Root exportiert. Subscriber sind schwach referenziert, asynchrone Handler laufen gemeinsam über `asyncio.gather()`.
- Modelle: `Device`, `DeviceStatus`, `DeviceStateMessage`, `DeviceEventMessage`, `DeviceAttributesMessage`, `DeviceCommandMessage`, `ThingStatusMessage`, `ThingPropertiesMessage`, `ThingEventMessage`, `MowerStatus`, `MowerCommand`, `MowerError`. `ThingParams` ist im Modul öffentlich, aber nicht am Paket-Root.
- Nur im Utility-Modul öffentlich: `setup_logger`, `parse_json`, `timestamp_to_datetime`, `datetime_to_timestamp`.

| Klasse | Erforderliche Konstruktorargumente | Callback-/Event-Schnittstelle |
|---|---|---|
| `MowerMQTT` | Broker; Port und Credentials besitzen Defaults | `async_subscribe_device()`/`subscribe_device()` akzeptieren synchrone `on_status_update(DeviceStatus)`- und `on_event(dict)`-Callbacks |
| `NavimowMQTT` | Broker, Port, Benutzername, Passwort, `list[Device]`; Benutzername/Passwort dürfen `None` sein, müssen aber angegeben werden | zuweisbare asynchrone Attribute `on_connected()`, `on_ready()`, `on_message(topic, bytes, device_id)`, `on_disconnected()` |
| `NavimowCloud` | `NavimowMQTT`, beliebiger Cloud-Client | `DataEvent`-Instanzen für MQTT-Event, Attributes, State, Ready, Connected und Disconnected |
| `NavimowCloudDevice` | `NavimowCloud`, `Device`, `StateManager` | `set_notification_callback()` registriert einen asynchronen Callback |
| `StateManager` | `Device` | öffentliche `DataEvent`-Attribute für Attributes, State, Event und Notification |
| `NavimowDeviceManager` | keine | keine Callbacks; Hinzufügen/Suche nach ID oder Name |
| `Event` / `DataEvent` | keine | asynchrone Weak-Reference-Subscriber über `+=`/`-=` bzw. `add_subscribers()`/`remove_subscribers()` |

Die Modellkonstruktoren stammen aus Dataclasses. `Device` verlangt ID, Name, Modell, Firmwareversion und Seriennummer; `DeviceStatus` Geräte-ID, Status und Batterie. State-, Event-, Attribute-, Command- und Thing-Klassen verlangen ihre deklarierten Nachrichtenfelder. Die `from_dict()`-Factories bilden den toleranten Parserpfad des SDK.

### Steuerfunktionen

`MowerAPI.async_send_command()`/`send_command()` unterstützen `START`, `STOP`, `PAUSE`, `RESUME` und `DOCK` über REST. `MowerClient` exponiert Start, Pause, Resume und Dock, aber keinen STOP-Wrapper. `NavimowSDK` bietet separat `start_mowing`, `pause`, `return_to_base` und `set_blade_height` über MQTT. Alle Steuerpfade liegen außerhalb des lesenden Meilensteins.

### Ausnahmen

- `MowerAPIError(message, status_code=None, error_code=None)` formatiert optionale HTTP- und Business-Codes.
- `MowerMQTTError(message)` kapselt MQTT-Verbindungs-/Subscriptionfehler.
- `MowerAuthError(message)` existiert und wird am Paket-Root importiert, fehlt aber versehentlich in `__all__`.
- `ERROR_MESSAGES` und `COMMAND_ERRORS` werden exportiert; letzteres wird von der Commandimplementierung nicht benutzt.

### Lebenszyklus und Herunterfahren

`MowerMQTT` besitzt `disconnect()` für den synchronen und `async_disconnect()` für den asynchronen Client. `NavimowMQTT`, `NavimowSDK` und `NavimowCloud` besitzen `disconnect()`. `NavimowHA.async_unload_entry()` ruft `NavimowSDK.disconnect()` auf.

`MowerAPI` besitzt die übergebene `aiohttp.ClientSession` nicht und hat kein `close()`; `__del__()` tut absichtlich nichts. `MowerClient` bietet keinen gemeinsamen Shutdown und schließt weder MQTT- noch HTTP-Ressourcen. Kontextmanager fehlen.

## README im Vergleich zur Implementierung

- Korrekt ist: Das SDK führt OAuth nicht selbst aus, und die gezeigten Discovery-/Commandmethoden existieren.
- „Sync and async interfaces“ gilt nicht einheitlich: `NavimowSDK` ist öffentlich synchron, `MowerAPI` fehlen einzelne synchrone Gegenstücke und die ältere asynchrone Subscription blockiert bis zum Disconnect.
- Das `MowerClient`-Beispiel nutzt Platzhalter-URLs; die Konstruktor-Defaults sind leer und nicht lauffähig. Die getrennt über REST gelieferten WebSocket-Credentials aus NavimowHA werden nicht erklärt.
- Das README zeigt einen einheitlichen Client, NavimowHA umgeht ihn jedoch zugunsten von `MowerAPI` plus `NavimowSDK`. Zwei MQTT-Abstraktionen besitzen inkompatible Topicmodelle. `MowerMQTT` markiert `device/<id>/status|event` als TODO, `NavimowMQTT` verwendet die belegten Downlink-Topics.
- Das README nennt weder REST-`STOP` noch MQTT-`set_blade_height`; `MowerClient` besitzt umgekehrt keinen STOP-Komfortwrapper.
- Paketmetadaten nennen Version `0.1.2`, `mower_sdk.__version__` dagegen `0.1.0`.
- `pyproject.toml` nennt MIT, README und Lizenztext GPL. Die Lizenzangaben sind inkonsistent.
- Shutdown/Ressourcenbesitz, Callback-Threading, Reconnect, Payloadformen und die Topic-Inkonsistenz zwischen `NavimowCloud` (dreiteiliges `navimow/...`) und `NavimowMQTT` (fünfteiliges Downlink-Topic) fehlen im README.

## Wesentliche Unsicherheiten

- OAuth-Scopes, Redirectdetails, genaue Tokenstruktur und Verfügbarkeit von Refresh-Tokens sind nicht belegt.
- Eine dynamische Regionswahl fehlt; die globale Gültigkeit der FRA-Hosts ist unbekannt.
- Reale Schemas für State-, Event- und Attribute-Payloads fehlen. Parser zeigen akzeptierte, nicht garantierte Felder.
- MQTT-Credential-Laufzeit und gerätebezogene Online-Semantik fehlen.
- `NavimowCloud._parse_mqtt_response()` erwartet `navimow/<id>/<channel>` und passt daher nicht zu den Downlink-Topics von `NavimowMQTT`. NavimowHA vermeidet diesen Pfad durch direkte Verwendung von `NavimowSDK`.
