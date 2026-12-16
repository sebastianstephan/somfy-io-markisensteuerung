# Technik: Funktionsweise und Designentscheidungen

Hier steht, wie die Steuerung funktioniert und warum sie so gebaut ist. Für den Nachbau
reicht die [Anleitung](anleitung.md).

## Überblick

```mermaid
sequenceDiagram
    participant HA as Home Assistant
    participant ESP as D1 mini (ESPHome)
    participant R as Relais
    participant IZY as Izymo (Mode 3)
    participant M as Markisenmotor

    HA->>ESP: cover.open_cover
    ESP->>R: relais_ausfahren AN
    R->>IZY: Kontakt S2 geschlossen
    IZY-->>M: Funk: hoch
    Note over M: fährt aus
    Note over ESP: wartet die Fahrzeit (42 s)
    ESP->>R: relais_ausfahren AUS
    R->>IZY: Kontakt S2 offen
    IZY-->>M: Funk: Stopp
```

Bei **Stopp** aus Home Assistant passiert dasselbe wie am Ende der Fahrzeit: Der ESP lässt
das Relais los, und der Izymo sendet den Stopp-Befehl.

## Warum der Izymo als Funkbrücke?

Somfy-io ist ein verschlüsseltes Funkprotokoll mit Rückkanal. Es gibt keine einfache
Möglichkeit, es mit einem selbstgebauten Funkmodul zu sprechen. Die üblichen Alternativen
sind:

| Ansatz | Nachteil |
|---|---|
| TaHoma-Box mit Home-Assistant-Integration | teuer, Cloud- oder Box-Abhängigkeit |
| Eine Fernbedienung zerlegen und die Tasten überbrücken | Lötarbeit, schwer zu warten |
| Den Motor direkt mit Relais schalten | Eingriff am 230-V-Motor, Garantie- und Sicherheitsrisiko |
| **Izymo Transmitter io** | **offizielles Somfy-Teil mit potenzialfreien Eingängen** |

Der Izymo ist dafür gedacht, einen gewöhnlichen Wandtaster in einen io-Sender zu
verwandeln. Genau das macht er auch hier, nur dass der „Taster“ ein Relais ist.

## Warum Mode 3?

Der Izymo deutet seine Eingänge je nach Modus unterschiedlich:

| Modus | Verhalten | Eignung |
|---|---|---|
| Mode 1 | Taster für Licht: jeder Druck schaltet um | Der Motor ignoriert die Befehle oder reagiert unvorhersehbar |
| Mode 2 | Schalter für Licht | ungeeignet |
| **Mode 3** | **Rollladen: fährt, solange gedrückt, stoppt beim Loslassen** | **eindeutig, sicher** |
| Mode 4 | Jalousie: kurz = Lamellen, lang = bis Endlage | kein Stopp durch Loslassen |

Mode 3 hat zwei Vorteile:

1. **Eindeutig:** „Relais an“ bedeutet immer „fahren“, „Relais aus“ bedeutet immer
   „stoppen“. Der ESP muss nicht wissen, was die Markise vorher getan hat.
2. **Sicher bei Fehlern:** Stürzt der ESP ab, startet er neu oder fällt der Strom aus, fällt
   das Relais ab, und der Izymo sendet Stopp. Die Markise bleibt stehen, statt
   unkontrolliert weiterzufahren.

## Position und `manual_control`

Die Markise meldet ihre Position nicht zurück. ESPHome schätzt sie deshalb über die
Fahrzeit (`time_based`-Cover): Bei 42 Sekunden für die ganze Strecke entsprechen
21 Sekunden 50 %.

Weil die Markise auch per Fernbedienung bewegt wird, kann diese Schätzung falsch sein.
Deshalb ist `manual_control: true` gesetzt:

- **Ein- und Ausfahren** laufen immer die **volle Fahrzeit**, egal welche Position
  angezeigt wird. Steht die Markise bei 50 % und du fährst sie ein, bleibt das Relais
  42 Sekunden geschlossen, obwohl die Markise schon nach etwa 21 Sekunden an der Endlage
  steht. Den Rest der Zeit hält der Motor selbst an.
- Danach stimmt die Position in Home Assistant wieder.
- **Zwischenpositionen** über den Regler (z. B. 50 %) fahren nur die nötige Zeit. Sie sind
  so genau wie die zuletzt bekannte Position.

Ohne `manual_control` würde die Steuerung nach einer Fahrt per Fernbedienung zu früh
stoppen, und „Einfahren“ wäre dann nicht wirklich ganz eingefahren. Das ist besonders für
den geplanten Windschutz wichtig.

Die Reserve von 2 Sekunden auf die gemessene Fahrzeit sorgt dafür, dass die Endlage sicher
erreicht wird. Der Izymo sendet nur beim Schließen und Öffnen des Kontakts einen Befehl. Wie
lange das Relais geschlossen bleibt, kostet daher keine Batterie.

## Relais

- **Schaltet bei LOW:** Das HL-52S zieht an, wenn sein Eingang auf LOW liegt. In ESPHome ist
  der Pin deshalb `inverted: true`. So bedeutet „an“ in der Konfiguration auch wirklich
  „Relais angezogen“.
- **Verriegelung:** Beide Relais stehen in einer `interlock`-Gruppe. Es kann nie Ein- und
  Ausfahren gleichzeitig geschaltet sein. Bei einem Richtungswechsel wartet ESPHome 500 ms
  (`interlock_wait_time`), bevor das andere Relais anzieht.
- **Sicherer Start:** `restore_mode: ALWAYS_OFF` sorgt dafür, dass nach einem Neustart
  beide Relais aus sind.
- **Pinwahl:** D1 (GPIO5) und D2 (GPIO4) haben beim Booten des ESP8266 keine
  Sonderfunktion, anders als z. B. D3, D4 und D8. Sie eignen sich daher gut für Relais.

Das HL-52S wird mit 5 V versorgt, der D1 mini schaltet die Eingänge aber mit 3,3 V. In
diesem Aufbau funktioniert das zuverlässig.

## Grenzen

- **Stopp nur für eigene Fahrten:** Der Stopp-Knopf in Home Assistant lässt die Relais los.
  Eine Fahrt, die mit der Fernbedienung gestartet wurde, stoppt er nicht, weil der Izymo
  dann gar nicht beteiligt ist.
- **Überschneidung mit der Fernbedienung:** Drückst du während einer Home-Assistant-Fahrt
  auf der Fernbedienung, sendet der Izymo am Ende der Fahrzeit trotzdem noch Stopp. Die
  Markise bleibt dann unter Umständen mitten in deiner Fernbedienungs-Fahrt stehen.
- **Keine Rückmeldung:** io-homecontrol hätte einen Rückkanal, der Izymo Transmitter ist
  aber ein reiner Sender. Ob ein Befehl angekommen ist, weiß der ESP nicht.
- **Reichweite:** Der Izymo ist für den Innenbereich gebaut (IP20). Laut Somfy reicht sein
  Funk 20 m durch zwei Betonwände.
- **Batterie:** Der Izymo läuft mit einer CR2430. Laut Somfy hält sie je nach Nutzung 4 bis
  7 Jahre. Ist sie schwach, leuchtet die orange LED, und der Izymo sendet nur noch bei
  jedem zweiten Schalten.

## Entitäten in Home Assistant

| Entität | Typ | Zweck |
|---|---|---|
| `cover.markise` | Markise | Ausfahren, Einfahren, Stopp, Position |
| `sensor.markise_wlan_signal` | Sensor | WLAN-Signalstärke in dBm |
| `button.markise_neustart` | Taste | D1 mini neu starten |
| `switch.markise_relais_ausfahren` | Schalter, Diagnose | einzelnes Relais, standardmäßig deaktiviert |
| `switch.markise_relais_einfahren` | Schalter, Diagnose | einzelnes Relais, standardmäßig deaktiviert |

Die Diagnose-Schalter umgehen die Positionsberechnung. Sie sind nur für Tests gedacht. Die
Entitäts-IDs können bei dir leicht abweichen, z. B. wenn du das Gerät umbenennst.

## Ausblick: Windschutz

Geplant ist ein Windsensor direkt am D1 mini, z. B. ein Schalenanemometer mit Impulsausgang
an einem freien Pin (ESPHome `pulse_counter`). Überschreitet die Windgeschwindigkeit einen
Grenzwert, fährt der ESP die Markise selbst ein und sperrt das Ausfahren für eine Weile.

Die Logik soll auf dem ESP laufen und nicht in Home Assistant. Dann funktioniert der Schutz
auch, wenn Home Assistant, das WLAN oder das Netzwerk ausfällt.
