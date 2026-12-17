# Fehlersuche

Geh die Kette von vorne nach hinten durch: **ESP → Relais → Izymo → Funk → Motor**. Mit
`tools/relais_test.py` testest du jedes Relais einzeln, ohne Home Assistant (siehe
[Anleitung, Schritt 7](anleitung.md#7-relais-und-richtungen-testen)).

## Schnelldiagnose

| Was du beobachtest | Wahrscheinliche Ursache | Abschnitt |
|---|---|---|
| Relais klickt nicht | ESP, Verkabelung zum Relais | [Relais klickt nicht](#relais-klickt-nicht) |
| Relais klickt, Izymo-LED bleibt dunkel | Klemmen, NO/NC | [Izymo reagiert nicht](#relais-klickt-izymo-reagiert-nicht) |
| Izymo-LED blinkt, Markise bewegt sich nicht | Modus oder Kopplung | [Markise reagiert nicht](#izymo-blinkt-markise-reagiert-nicht) |
| Markise fährt falsch herum | Pins vertauscht | [Falsche Richtung](#markise-fährt-in-die-falsche-richtung) |
| Markise fährt nur kurz an | falscher Modus | [Fährt nur kurz](#markise-fährt-nur-kurz-an-oder-stoppt-nicht) |
| Home Assistant findet das Gerät nicht | Netzwerk, Schlüssel | [Home Assistant](#home-assistant-verbindet-sich-nicht) |

## Relais klickt nicht

- Ist der D1 mini im WLAN? Das Protokoll zeigt es:
  `.venv/bin/esphome logs markise.yaml --device 192.168.x.y`
- Sind `5V`, `G`, `D1` und `D2` richtig mit `VCC`, `GND`, `IN1` und `IN2` verbunden?
- Leuchtet die Betriebs-LED auf dem HL-52S, falls vorhanden? Wenn nicht, fehlt die
  Versorgung.
- Das Netzteil muss genug Strom für den D1 mini und zwei Relais liefern. 1 A reicht.

## Relais klickt, Izymo reagiert nicht

Die grüne **RADIO**-LED am Izymo blinkt bei jedem Funksignal kurz auf. Bleibt sie dunkel:

- **Liegen die Adern an NO?** Hängen sie an NC, ist der Kontakt in Ruhe geschlossen und
  öffnet beim Klicken. Der Izymo sieht dann einen dauerhaft gedrückten Taster. Zur
  Erkennung von NO und NC siehe [Anleitung, Schritt 4](anleitung.md#4-verkabeln).
- **Sitzen die Adern fest** in den Schraubklemmen?
- **Ist die Batterie leer?** Bei schwacher Batterie leuchtet die orange LED, und der Izymo
  sendet nur noch bei jedem zweiten Schalten. Ersatz: CR2430.

## Izymo blinkt, Markise reagiert nicht

Das war bei der Inbetriebnahme der häufigste Fehler. Der Izymo sendet nur und bekommt keine
Rückmeldung. Er blinkt deshalb auch, wenn der Motor gar nicht zuhört.

1. **Modus prüfen.** Es muss **nur die untere rote LED** neben ⇅Ⓜ leuchten (Mode 3).
   Leuchten alle drei, ist Mode 4 aktiv. Leuchtet eine der oberen, ist ein Licht-Modus
   aktiv, und der Motor ignoriert die Befehle. Siehe
   [Anleitung, Schritt 2](anleitung.md#2-izymo-auf-mode-3-stellen).
2. **Erst nach dem Modus die Kopplung prüfen.** Bewegt sich die Markise in Mode 3 immer noch
   nicht, koppel **PROG 2** (PROG an der Fernbedienung, dann PROG 2 am Izymo) und teste
   danach sofort beide Richtungen. Reagiert eine Richtung weiterhin nicht, koppel
   zusätzlich **PROG 1**. Siehe [Anleitung, Schritt 3](anleitung.md#3-izymo-mit-der-markise-koppeln).
3. **Nur einmal pro Kanal koppeln.** Koppeln und Entkoppeln sind derselbe Ablauf. Wer
   mehrmals hintereinander koppelt, schaltet zwischen gekoppelt und entkoppelt hin und her.
4. **Reichweite:** Leg den Izymo testweise näher an die Markise, z. B. ans Fenster.
5. **Funksystem:** Der Izymo funktioniert nur mit io-Motoren, nicht mit RTS.

## Markise fährt in die falsche Richtung

Ob Somfy-„hoch“ bei einer Markise Ausfahren oder Einfahren bedeutet, hängt vom Einbau ab. Die
Pins in `markise.yaml` tauschen und neu aufspielen:

```yaml
substitutions:
  pin_ausfahren: D2
  pin_einfahren: D1
```

## Markise fährt nur kurz an oder stoppt nicht

- **Fährt nur kurz und bleibt stehen, obwohl das Relais noch angezogen ist:** Der Izymo
  steht nicht auf Mode 3.
- **Fährt bis zur Endlage, Stopp wirkt nicht:** Wahrscheinlich ist Mode 4 aktiv.
- **Stopp in Home Assistant wirkt nicht bei einer Fahrt per Fernbedienung:** Das ist
  erwartet, siehe [Technik, Grenzen](technik.md#grenzen).

## Ein- oder Ausfahren dauert länger, als die Markise braucht

Das ist gewollt. Ein- und Ausfahren laufen immer die volle Fahrzeit, damit die Endlage
sicher erreicht wird, auch nach einer Fahrt per Fernbedienung. Der Motor hält an der
Endlage selbst an. Mehr dazu in [Technik, Position und `manual_control`](technik.md#position-und-manual_control).

## Position in Home Assistant stimmt nicht

Nach einer Fahrt per Fernbedienung kennt der ESP die Position nicht. Fahr die Markise
einmal über Home Assistant ganz ein oder ganz aus, dann stimmt sie wieder.

Stimmen auch Zwischenpositionen dauerhaft nicht, sind die Fahrzeiten in `markise.yaml`
falsch. Miss sie neu, siehe [Anleitung, Schritt 8](anleitung.md#8-fahrzeit-messen-und-eintragen).

## Home Assistant verbindet sich nicht

- **„Handshake failed“ oder Frage nach dem Schlüssel:** Der `api_key` aus `secrets.yaml`
  muss in Home Assistant eingetragen sein. Hast du den Schlüssel geändert, verlangt
  Home Assistant eine neue Authentifizierung.
- **Ein altes Gerät mit derselben Hardware** ist noch in Home Assistant eingetragen: Lösch
  den alten Eintrag und füge das Gerät **Markise** neu hinzu.
- **Gerät wird nicht automatisch gefunden:** Die automatische Suche (mDNS) funktioniert nur
  im selben Netz. Füge das Gerät dann von Hand mit IP-Adresse und Port `6053` hinzu.
- **IP-Adresse hat sich geändert:** Leg im Router eine feste IP für den D1 mini fest.

## WLAN-Daten ändern

Ist das gespeicherte WLAN nicht erreichbar, öffnet der D1 mini nach etwa einer Minute den
Hotspot **Markise-Setup**. Verbinde dich mit dem `ap_password` aus der `secrets.yaml`. Auf
der Seite, die sich öffnet, trägst du das neue WLAN ein.

Alternativ trägst du die neuen Daten in `secrets.yaml` ein und flashst per USB.
