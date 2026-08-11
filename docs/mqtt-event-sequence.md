# MQTT-Ereignisfolgen

> Automatisch beobachtete, zeitlich sortierte Zustandsfolgen. Sie belegen keine
> Kausalität oder vollständige Zustandsmaschine.

## Zustandsfolgen je Gerät

### Gerät 1

isRunning → isDocking → isDocked

### Gerät 2

isDocked → isRunning → isPaused → isRunning → isPaused → isRunning → isDocking → isDocked → isIdel → isDocked → isRunning → isDocking → isDocked → isIdel → isDocked → isRunning → isPaused → isDocked → isRunning → isDocking → isRunning → isDocking → isDocked → isIdel → isDocked → isRunning → isIdel → isRunning → isIdel → isRunning → isIdel → isRunning → isIdel → isRunning → isIdel → isDocking → isDocked → isRunning → isIdel → isRunning → isIdel → isDocking → isDocked → isDocking → isDocked → isIdel → isDocked → isRunning → isPaused → isDocking → isPaused → isDocking → isPaused → isDocking → isPaused → isRunning → isPaused → isDocking → isPaused → isDocking → isPaused → isDocking → isDocked → isIdel → isDocked → isRunning → isDocking → isDocked → isRunning → isPaused → isDocking → isDocked → isIdel → isDocked → isRunning → isDocking → isDocked → isRunning → isDocking → isDocked → isIdel → isDocked → isRunning → isDocking → isDocked → isIdel → isDocked → isRunning → isDocking → isDocked → isIdel → isDocked → isRunning → isDocking → isDocked → isIdel → isDocked

## Beobachtete Übergänge

| Von | Nach | Anzahl |
|---|---|---:|
| isDocking | isDocked | 15 |
| isDocked | isRunning | 14 |
| isRunning | isDocking | 11 |
| isDocked | isIdel | 10 |
| isIdel | isDocked | 10 |
| isRunning | isIdel | 7 |
| isPaused | isDocking | 7 |
| isRunning | isPaused | 6 |
| isIdel | isRunning | 5 |
| isDocking | isPaused | 5 |
| isPaused | isRunning | 3 |
| isIdel | isDocking | 2 |
| isPaused | isDocked | 1 |
| isDocking | isRunning | 1 |
| isDocked | isDocking | 1 |
