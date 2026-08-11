# Sicherheit

Sicherheitsprobleme bitte nicht in öffentlichen Issues melden. Verwende nach der Veröffentlichung
die private Funktion **Security → Report a vulnerability** des GitHub-Repositories. Solange diese
Funktion noch nicht verfügbar ist, kontaktiere die Maintainer über einen ausdrücklich als privat
ausgewiesenen Kanal. Teile niemals Tokens, Passwörter oder vollständige Cloud-Payloads.

Unterstützt wird jeweils die neueste veröffentlichte Version. Sicherheitskorrekturen werden im
Changelog gekennzeichnet; für ältere Versionen gibt es keine garantierten Backports.

Der erste Meilenstein ist strikt read-only: keine Command-Topics, keine Shell-Ausführung und keine SDK-/REST-Steueraufrufe. Credentials kommen ausschließlich aus Umgebung oder `.env`, werden redigiert und nicht persistiert. Die `.env`-Datei ist ignoriert.

Der Dienst begrenzt Cloud-Payloads, validiert lokale Topicsegmente, setzt HTTP-Timeouts und trennt Cloud-MQTT vom lokalen Publisher. Für den echten Betrieb werden TLS und Zugriffskontrolle am lokalen Broker empfohlen.
