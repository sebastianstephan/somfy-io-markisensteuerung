# Somfy-Markisensteuerung mit ESPHome

Eine Somfy-io-Markise über Home Assistant **ausfahren, einfahren, stoppen und auf eine
Position fahren**, ohne TaHoma-Box und ohne Eingriff in die Markise oder den Motor.

Ein ESP8266 mit ESPHome schaltet über zwei Relais die Eingänge eines
**Somfy Izymo Transmitter io**. Der Izymo funkt die Befehle an den Markisenmotor, genau wie
eine Fernbedienung. Die vorhandene Somfy-Fernbedienung funktioniert weiter wie gewohnt.

```mermaid
flowchart LR
    HA[Home Assistant] -- WLAN / ESPHome-API --> ESP[Wemos D1 mini<br/>ESPHome]
    ESP -- D1 / D2 --> REL[HL-52S<br/>2 Relais]
    REL -- potenzialfreie Kontakte --> IZY[Somfy Izymo<br/>Transmitter io]
    IZY -. io-homecontrol 868 MHz .-> MOT[Markisenmotor io]
    FB[Somfy-Fernbedienung io] -. io-homecontrol .-> MOT
```

## Funktionen

- Markise in Home Assistant als echte Markise (`cover`, Geräteklasse `awning`) mit
  Ausfahren, Einfahren, Stopp und Positionsregler
- Position wird über die Fahrzeit geschätzt
- Ein- und Ausfahren laufen immer bis zur Endlage, auch nach Bedienung per Fernbedienung
- Die beiden Relais sind gegeneinander verriegelt und nach einem Neustart immer aus
- Updates über WLAN, Notfall-Hotspot, falls das WLAN nicht erreichbar ist
- Keine Cloud, keine TaHoma-Box, kein Eingriff am 230-V-Motor

## Komponenten

| Komponente | Typ | Aufgabe |
|---|---|---|
| Mikrocontroller | **Wemos D1 mini** (ESP8266EX, 4 MB Flash) | WLAN, ESPHome-Firmware |
| Relaismodul | **HL-52S v1.0**, 2 Kanäle, 5 V, schaltet bei LOW | Schließt die Kontakte am Izymo |
| Funksender | **Somfy Izymo Transmitter io** (Ref. 1822609), Batterie CR2430 | Macht aus Kontakten io-Funkbefehle |
| Markise | Somfy-**io**-Motor mit io-Fernbedienung | wird gesteuert |
| Netzteil | 5 V USB, z. B. ein altes Handy-Ladegerät | Versorgung für D1 mini und Relais |
| Kabel | Dupont-Kabel (Buchse/Buchse) | Verbindung D1 mini ↔ Relaismodul |

| Software | Version |
|---|---|
| [ESPHome](https://esphome.io) | 2026.11.3 |
| [Home Assistant](https://www.home-assistant.io) | mit ESPHome-Integration (bei jeder Installation dabei) |

> [!IMPORTANT]
> Der Izymo Transmitter **io** funktioniert nur mit Somfy-**io**-Motoren (io-homecontrol).
> Ältere RTS-Motoren (z. B. mit einer Telis-Fernbedienung ohne „io“) verwenden ein anderes
> Funksystem und brauchen eine andere Lösung.

## Verkabelung

```
Wemos D1 mini        HL-52S
  5V  ─────────────── VCC
  G   ─────────────── GND
  D1  ─────────────── IN1   (Ausfahren)
  D2  ─────────────── IN2   (Einfahren)

HL-52S               Izymo Transmitter io
  Relais 1  COM ───── weiß  (COM)
  Relais 1  NO  ───── gelb  (S2, Somfy „hoch“)
  Relais 2  COM ───── weiß  (COM)
  Relais 2  NO  ───── grün  (S1, Somfy „runter“)
```

Die weiße Ader des Izymo geht an beide COM-Klemmen. Bei meiner Markise bedeutet
Somfy-„hoch“ Ausfahren. Ist es bei dir umgekehrt, tauschst du in `markise.yaml` einfach
die beiden Pins.

Der Izymo muss auf **Mode 3 (Rollladen)** stehen: Die Markise fährt, solange ein Kontakt
geschlossen ist, und stoppt beim Öffnen.

## Schnellstart

```bash
git clone https://github.com/sebastianstephan/somfy-io-markisensteuerung.git
cd somfy-io-markisensteuerung
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

cp secrets.example.yaml secrets.yaml      # WLAN und Schlüssel eintragen
.venv/bin/esphome run markise.yaml         # erstes Mal per USB
```

Danach fügst du in Home Assistant unter *Einstellungen → Geräte & Dienste* das gefundene
ESPHome-Gerät **Markise** hinzu.

Die vollständige Schritt-für-Schritt-Anleitung, inklusive Izymo-Einrichtung und Kopplung,
steht in **[docs/anleitung.md](docs/anleitung.md)**.

## Dokumentation

| Dokument | Inhalt |
|---|---|
| [docs/anleitung.md](docs/anleitung.md) | Aufbau und Inbetriebnahme Schritt für Schritt |
| [docs/technik.md](docs/technik.md) | Funktionsweise, Designentscheidungen und Grenzen |
| [docs/fehlersuche.md](docs/fehlersuche.md) | Typische Probleme und ihre Lösung |

## Projektstruktur

```
markise.yaml           ESPHome-Konfiguration (die Firmware)
secrets.example.yaml   Vorlage für WLAN-Daten und Schlüssel
requirements.txt       Python-Abhängigkeiten (ESPHome)
tools/relais_test.py   Relais direkt vom Rechner aus schalten, für die Inbetriebnahme
docs/                  Anleitung, Technik, Fehlersuche
```

## Ausblick

- **Windschutz:** Ein Windsensor (z. B. ein Schalenanemometer mit Impulsausgang) direkt am
  D1 mini, der die Markise bei zu starkem Wind einfährt. Die Logik soll auf dem ESP laufen,
  damit der Schutz auch funktioniert, wenn Home Assistant nicht erreichbar ist.

## Haftungsausschluss

Dies ist ein privates Projekt ohne Verbindung zu Somfy. „Somfy“, „Izymo“ und
„io-homecontrol“ sind Marken ihrer jeweiligen Inhaber. Nachbau und Nutzung auf eigene
Gefahr. Eine automatisch gesteuerte Markise kann durch Wind, Regen oder Hindernisse Schaden
nehmen oder anrichten. Verlass dich nicht allein auf diese Steuerung, um sie zu schützen.

## Lizenz

[MIT](LICENSE)
