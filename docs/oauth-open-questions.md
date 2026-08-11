# Offene Fragen zum experimentellen OAuth-Flow

## Belegter Stand

Die Konstanten in `navimow2mqtt.auth.oauth_config` stammen ausschließlich aus
`references/NavimowHA/custom_components/navimow/const.py` am analysierten Commit
`2331841f1fbb5b28440228426469d2ceab0cbb28`. NavimowHA verwendet in `auth.py`
Home Assistants `LocalOAuth2Implementation`, ergänzt `channel=homeassistant` und überlässt
Redirect sowie Tokenaustausch der Home-Assistant-Basisklasse.

`navimow-auth login` bildet deshalb experimentell einen lokalen Authorization-Code-Flow ab.
Die Authorize-URL enthält genau `client_id`, `redirect_uri`, `state` und
`channel=homeassistant`. Es wird kein Scope ergänzt. Es werden keine PKCE-Felder ergänzt, weil
NavimowHA die lokale OAuth-Klasse und nicht die PKCE-Variante verwendet. Dies ist eine
Codeableitung und keine durch einen echten Login bestätigte Serveranforderung.

Der Tokenrequest verwendet einmalig Form-Daten (`application/x-www-form-urlencoded`) mit
`grant_type=authorization_code`, `code`, `redirect_uri`, `client_id` und `client_secret` sowie
`Accept: application/json`. Bei Ablehnung erfolgt kein automatischer JSON-Retry.

## Nicht geklärt

- Es ist unbekannt, ob Segway beliebige `localhost`-Redirect-URIs und insbesondere
  `http://127.0.0.1:8765/oauth/callback` akzeptiert.
- Die allgemeine Gültigkeit der festen FRA-Endpunkte für Konten anderer Regionen ist nicht
  belegt; eine Regionsauswahl wird nicht erfunden.
- Der vollständige erfolgreiche Tokenresponse ist weiterhin nicht als stabiles Schema belegt.
  Der Parser akzeptiert deshalb nur ein flaches, nicht leeres `access_token` sowie optional
  `refresh_token`, `token_type`, `expires_in` und `expires_at`. Ein verschachteltes `data`-Objekt
  wird erst nach einem sicheren realen Test unterstützt.
- Die aktuelle Tokendatei belegt einen Refresh-Token und `expires_in=3600`; die allgemeine
  Laufzeit, Rotation und langfristige Gültigkeit für andere Konten bleiben offen.
- Die statische Client-Konfiguration ist im offiziellen Repository enthalten. Ob Segway ihre
  Nutzung außerhalb Home Assistants dauerhaft unterstützt, ist unbekannt.

Ein Diagnosemodus zeigt nur URL/Redirect, Status, Content-Type, Feldnamen und Bodylänge. Codes,
Tokens, Client-Secret, Cookies, Header und vollständige Responses bleiben verborgen.

Die Bridge liest die erzeugte Datei automatisch. Ein numerisches `expires_at` oder die Kombination
aus `obtained_at` und `expires_in` wird lokal zur Ablaufprüfung verwendet. Der Refresh sendet an
denselben offiziellen Token-Endpunkt ausschließlich Form-Daten mit `grant_type=refresh_token`,
`refresh_token`, `client_id` und `client_secret`. Scope, PKCE und alternative Retryformate werden
nicht ergänzt. Ohne rotierten Refresh-Token bleibt der vorhandene erhalten; eine Rotation ersetzt
ihn atomisch.
