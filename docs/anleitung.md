# Anleitung: Aufbau und Inbetriebnahme

Diese Anleitung führt vom Auspacken der Teile bis zur fertigen Markise in Home Assistant.
Rechne mit etwa einer Stunde. Eine Übersicht über die Komponenten steht in der
[README](../README.md#komponenten).

## Inhalt

1. [Voraussetzungen](#1-voraussetzungen)
2. [Izymo auf Mode 3 stellen](#2-izymo-auf-mode-3-stellen)
3. [Izymo mit der Markise koppeln](#3-izymo-mit-der-markise-koppeln)
4. [Verkabeln](#4-verkabeln)
5. [Software einrichten](#5-software-einrichten)
6. [Firmware aufspielen](#6-firmware-aufspielen)
7. [Relais und Richtungen testen](#7-relais-und-richtungen-testen)
8. [Fahrzeit messen und eintragen](#8-fahrzeit-messen-und-eintragen)
9. [In Home Assistant einbinden](#9-in-home-assistant-einbinden)
10. [Spätere Updates](#10-spätere-updates)

## 1. Voraussetzungen

- Eine Markise mit **Somfy-io-Motor** und einer funktionierenden **io-Fernbedienung**.
  Auf der Fernbedienung steht in der Regel „io“.
- Home Assistant mit Zugriff auf dein WLAN. Die ESPHome-Integration ist bei jeder
  Installationsart dabei, auch bei Home Assistant im Docker-Container. Ein
  ESPHome-Add-on brauchst du nicht.
- Ein Rechner mit Python 3 und einem USB-Kabel für den D1 mini.
- Die Teile aus der [Komponentenliste](../README.md#komponenten).

## 2. Izymo auf Mode 3 stellen

Der Izymo kennt vier Modi. Neben der **MODE**-Taste sitzen drei rote LEDs, jede neben einem
Symbol. Welche davon leuchtet, zeigt den Modus:

| Was leuchtet | Modus | Verwendung |
|---|---|---|
| nur die **obere** LED (Taster + Lampe) | Mode 1 | Licht per Taster, Werkseinstellung |
| nur die **mittlere** LED (Schalter + Lampe) | Mode 2 | Licht per Schalter |
| nur die **untere** LED (⇅ mit Ⓜ) | **Mode 3** | **Rollladen: das brauchen wir** |
| **alle drei** LEDs | Mode 4 | Jalousie |

1. Die **MODE**-Taste kurz drücken, bis **nur die untere LED** neben ⇅Ⓜ leuchtet.
2. Loslassen und 2 Sekunden warten. Die LED blinkt dreimal zur Bestätigung.

In Mode 3 steuert die gelbe Ader (S2) „hoch“ und die grüne Ader (S1) „runter“. Die
Markise fährt, solange einer der Kontakte geschlossen ist, und stoppt, wenn er wieder
geöffnet wird.

> [!NOTE]
> Der Modus betrifft nur den Izymo. Die Somfy-Fernbedienung funkt direkt an den Motor und
> funktioniert unverändert weiter.

## 3. Izymo mit der Markise koppeln

Gekoppelt wird mit der vorhandenen Fernbedienung. Stell dich dafür in Sichtweite der
Markise. Stell den Izymo **vorher auf Mode 3** (Schritt 2).

Der Izymo hat zwei Kopplungstasten: **PROG 1** für Kanal S1 (grün) und **PROG 2** für
Kanal S2 (gelb).

1. Auf der Rückseite der Fernbedienung die **PROG**-Taste drücken, bis die Markise kurz
   ruckt (etwa 2 Sekunden). Dann sofort loslassen.
2. Am Izymo die Taste **PROG 2** kurz drücken.
3. Die Markise ruckt erneut. Kanal S2 ist gekoppelt.

Danach beide Richtungen testen (Schritt 7). Reagiert eine Richtung nicht, koppelst du
zusätzlich **PROG 1** auf dieselbe Weise.

> [!NOTE]
> Bei meinem Aufbau hat die Markise erst reagiert, nachdem ich **PROG 2** gekoppelt hatte.
> PROG 1 war zu dem Zeitpunkt vermutlich schon gekoppelt. Ob in Mode 3 beide Kanäle
> gekoppelt sein müssen oder einer reicht, geht aus der Somfy-Anleitung nicht hervor.

> [!WARNING]
> **Koppeln und Entkoppeln sind derselbe Ablauf.** Ist ein Kanal schon gekoppelt, löschst
> du ihn damit wieder, und die Markise ruckt dabei genauso. Koppel jeden Kanal deshalb nur
> **einmal** und teste dann. Wer mehrmals hintereinander koppelt, schaltet zwischen
> gekoppelt und entkoppelt hin und her.

## 4. Verkabeln

> [!CAUTION]
> Am Izymo liegt **keine** Netzspannung an, und er darf auch nie mit 230 V verbunden werden.
> Die Relais schalten ihn nur über potenzialfreie Kontakte. Am Markisenmotor selbst wird
> nichts verändert.

### D1 mini mit dem Relaismodul verbinden

| D1 mini | HL-52S |
|---|---|
| `5V` | `VCC` |
| `G` | `GND` |
| `D1` | `IN1` |
| `D2` | `IN2` |

### Izymo mit den Relais verbinden

Jedes Relais hat drei Schraubklemmen:

| Klemme | Bedeutung |
|---|---|
| **COM** (meist die mittlere) | gemeinsamer Anschluss |
| **NO**, „normally open“ (Schließer) | wird nur verbunden, wenn das Relais anzieht |
| **NC**, „normally closed“ (Öffner) | ist in Ruhe verbunden, **nicht verwenden** |

Auf der Platine ist neben den Klemmen ein kleines Schaltersymbol aufgedruckt. Die Seite,
bei der die Linie die Mitte berührt, ist NC. Die Seite mit der Lücke ist NO.

| HL-52S | Izymo |
|---|---|
| Relais 1 `COM` | weiß (COM) |
| Relais 1 `NO` | gelb (S2) |
| Relais 2 `COM` | weiß (COM) |
| Relais 2 `NO` | grün (S1) |

Die weiße Ader geht an beide COM-Klemmen. Dafür kannst du z. B. eine kurze Brücke
zwischen den beiden COM-Klemmen einsetzen.

## 5. Software einrichten

```bash
git clone https://github.com/sebastianstephan/somfy-io-markisensteuerung.git
cd somfy-io-markisensteuerung
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Dann die Zugangsdaten anlegen:

```bash
cp secrets.example.yaml secrets.yaml
openssl rand -base64 32     # Ergebnis als api_key eintragen
openssl rand -hex 16        # Ergebnis als ota_password eintragen
openssl rand -hex 8         # Ergebnis als ap_password eintragen
```

In `secrets.yaml` trägst du außerdem den Namen und das Passwort deines WLANs ein. Die Datei
steht in `.gitignore` und wird nicht veröffentlicht. Hebe den `api_key` auf, Home Assistant
fragt später danach.

## 6. Firmware aufspielen

Den D1 mini per USB anschließen und flashen:

```bash
.venv/bin/esphome run markise.yaml
```

ESPHome fragt, welche Schnittstelle es verwenden soll. Wähle den USB-Port, z. B.
`/dev/cu.usbserial-…` auf dem Mac oder `COM3` unter Windows. Der erste Durchlauf lädt die
Toolchain herunter und dauert einige Minuten.

Nach dem Flashen zeigt ESPHome das Protokoll des D1 mini an. Darin sollte nach ein paar
Sekunden stehen:

```
[I][wifi]: Connected
[C][wifi]:   IP Address: 192.168.x.y
```

Notier dir die IP-Adresse. Am besten legst du sie im Router als **feste IP** für den D1 mini
fest.

Kommt keine WLAN-Verbindung zustande, öffnet der D1 mini nach etwa einer Minute den
Hotspot **Markise-Setup** (Passwort: `ap_password` aus der `secrets.yaml`). Darüber kannst
du die WLAN-Daten neu eintragen.

## 7. Relais und Richtungen testen

Mit `tools/relais_test.py` schaltest du ein einzelnes Relais direkt vom Rechner aus, ohne
Home Assistant:

```bash
.venv/bin/python tools/relais_test.py aus 3000 --host 192.168.x.y   # 3 s „ausfahren“
.venv/bin/python tools/relais_test.py ein 3000 --host 192.168.x.y   # 3 s „einfahren“
```

Dabei sollte Folgendes passieren:

1. Das Relais klickt, und seine rote LED leuchtet.
2. Die grüne **RADIO**-LED am Izymo blinkt kurz, wenn das Relais anzieht, und noch einmal,
   wenn es loslässt.
3. Die Markise fährt etwa 3 Sekunden und bleibt dann stehen.

**Fährt die Markise in die falsche Richtung,** tauschst du in `markise.yaml` die Pins:

```yaml
substitutions:
  pin_ausfahren: D2
  pin_einfahren: D1
```

Klappt etwas nicht, findest du die Lösung in der [Fehlersuche](fehlersuche.md).

## 8. Fahrzeit messen und eintragen

Die Position in Home Assistant wird über die Fahrzeit berechnet. Fahr die Markise mit der
Fernbedienung von ganz aus bis ganz ein und stopp die Zeit, dann auch in die andere
Richtung. Trag die Zeiten mit 1 bis 2 Sekunden Reserve in `markise.yaml` ein:

```yaml
substitutions:
  fahrzeit_aus: 42s
  fahrzeit_ein: 42s
```

Ab jetzt geht das Aufspielen über WLAN:

```bash
.venv/bin/esphome run markise.yaml --device 192.168.x.y
```

## 9. In Home Assistant einbinden

1. *Einstellungen → Geräte & Dienste* öffnen. Meist wird das Gerät **Markise** schon
   automatisch gefunden. Sonst: **Integration hinzufügen → ESPHome**, Host `192.168.x.y`,
   Port `6053`.
2. Den `api_key` aus der `secrets.yaml` als Schlüssel eintragen.
3. Das Gerät einem Bereich zuweisen, z. B. Terrasse.

Danach gibt es die Entität `cover.markise` mit Ausfahren, Einfahren und Stopp. Den
**Positionsregler** siehst du, wenn du auf die Markise klickst. Dauerhaft auf dem Dashboard
erscheint er, wenn du in der Kachel unter **Funktionen** die Position hinzufügst.

Außerdem gibt es eine Neustart-Taste, die WLAN-Signalstärke und zwei
Diagnose-Schalter für die einzelnen Relais. Die Diagnose-Schalter sind standardmäßig
deaktiviert. Für den Alltag brauchst du sie nicht.

## 10. Spätere Updates

Änderungen an `markise.yaml` spielst du über WLAN auf:

```bash
.venv/bin/esphome run markise.yaml --device 192.168.x.y
```

ESPHome aktualisierst du mit:

```bash
.venv/bin/pip install --upgrade esphome
```
