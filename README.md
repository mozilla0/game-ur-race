<p align="center"><img src="bilder/logo.svg" alt="Kehrenkönig" width="560"></p>

<h1 align="center">Kehrenkönig</h1>

<p align="center">3D-Kartrennen über fünf Alpenpässe, für bis zu vier Spieler im Splitscreen, online oder allein gegen den Computer. Das Handy wird auf Wunsch zum Controller.<br>Läuft im Browser und dient als Prototyp für eine spätere Version auf dem Apple TV.</p>

<p align="center"><img src="bilder/klausen.gif" alt="Überholmanöver neben dem Postauto am Klausenpass" width="640"></p>

| Dorfumfahrung in Andermatt | Kopfsteinpflaster in der Tremola |
|---|---|
| ![Zwei Karts im Splitscreen in Andermatt](bilder/gotthard.gif) | ![Kart überholt einen Wohnwagen in der Tremola](bilder/tremola.gif) |

## Starten

`index.html` im Browser öffnen. Es braucht keine Installation, aber eine Internetverbindung: Three.js und die Schriften werden online geladen.

## Modi

- **Rennen:** allein gegen drei Computergegner (leicht, mittel oder schwer) oder zu zweit bis zu viert im Splitscreen.
- **Alpen-Cup:** alle fünf Pässe nacheinander mit 10, 7, 5 und 3 Punkten, am Schluss mit Siegerehrung.
- **Zeitfahren:** allein gegen die Uhr. Die beste Fahrt pro Pass wird im Browser gespeichert und fährt beim nächsten Mal als durchsichtiger Geist mit.

| Fahrer | Stärke | Schwäche |
|---|---|---|
| Uristier | Höchsttempo | Antritt, Lenkung |
| Murmeli | Antritt | leicht weniger Tempo |
| Steinbock | neben der Strasse und am Berg | leicht weniger Tempo |
| Bergfuchs | Lenkung, Drift | neben der Strasse |

Items: Turbo, Ölfleck, Schild, rollender Käselaib, Alphorn und Nebel. Wer hinten liegt, bekommt eher Aufholhilfen.

## Online spielen

1. Im Menü auf **Online spielen** und **Raum eröffnen** klicken, dann den Link oder den Code verschicken.
2. Wer den Link öffnet, ist im Raum. Bis zu vier Spieler, freie Karts fährt der Computer.
3. Der Gastgeber wählt Strecke, Modus und Stärke und startet. Das geht für einzelne Rennen und für den Alpen-Cup.

Jeder Computer rechnet sein eigenes Kart, die Lenkung reagiert deshalb ohne Verzögerung. Verbunden wird direkt über WebRTC, sonst über den gleichen Umweg wie beim Handy. Eine Pause gibt es online nicht. Das Spielfenster muss sichtbar bleiben, vor allem beim Gastgeber: Im Hintergrund bremst der Browser das Spiel.

## Verkehr

In beide Richtungen sind Autos, Wohnwagengespanne, Postautos, Velos und Töffs unterwegs. Wer hupt, bekommt Platz. Dazu kommt ab und zu ein Polizeiauto mit Blaulicht entgegen oder überholt von hinten, dann heisst es Platz machen.

## Handy als Controller

<img src="bilder/handy.jpg" alt="Steuerung auf dem Handy mit Lenkrad, Hupe, Turbo, Bremse und Drift" width="480">

1. Im Menü auf **Handy als Controller** klicken und den QR-Code mit dem Handy scannen. Bis zu vier Handys gehen gleichzeitig.
2. Kart wählen und losfahren, zu mehreren oder mit **Allein gegen den Computer**. Allein fährt das Handy, das startet. Strecke, Start und Pause lassen sich auch vom Handy aus bedienen.
3. Gelenkt wird mit dem Daumen oder durch Neigen, Gas gibt das Handy automatisch oder per Taste.

Eine Website kann ein Handy nicht als Bluetooth-Controller anmelden, deshalb läuft die Verbindung über WebRTC. Am besten sind Handy und Computer im gleichen WLAN. Blockiert eine Firewall oder das WLAN die direkte Verbindung, wechselt das Handy nach ein paar Sekunden von selbst auf einen Umweg über das Internet.

Der QR-Code zeigt auf `controller.html` bei GitHub Pages. Dafür muss Pages im Repo eingeschaltet sein (Settings, Pages, Branch `main`, Ordner `/`). Eine andere Adresse kommt in `HANDY.seite` in `index.html`.

Den Verbindungsaufbau vermittelt der öffentliche Server von [PeerJS](https://peerjs.com). Der Umweg läuft über den öffentlichen MQTT-Server von HiveMQ. Dort laufen nur Spieldaten durch (Lenkung, Tasten, Rang), sie sind dort aber nicht vor Dritten geschützt. Ein eigener MQTT-Server wird in `HANDY.ersatz` und `ERSATZ` eingetragen, leer schaltet den Umweg aus. Ein eigener PeerJS-Server wird in `HANDY.vermittler` (`index.html`) und `VERMITTLER` (`controller.html`) eingetragen.

## Strecken

| Pass | Von – nach | Besonderes |
|---|---|---|
| Gotthard | Göschenen – Airolo | Teufelsbrücke, Bahnübergang mit Dorfumfahrung, Kreisel, gepflasterte Tremola |
| Klausen | Unterschächen – Linthal | sehr schmale Strasse, Abgrund rechts, Postautos, Kühe auf dem Urnerboden |
| Susten | Wassen – Innertkirchen | vier Tunnel, Steingletscher, viele Töffs |
| Furka | Realp – Gletsch | Hotel in der Kehre, Rhonegletscher |
| Oberalp | Andermatt – Sedrun | Oberalpsee mit Leuchtturm |

Alle Strecken sind nachempfunden und stark verkleinert. Sie beruhen nicht auf Kartendaten.

### Bilder

| | |
|---|---|
| **Zu viert am Klausen** ![Vier Karts im Splitscreen](bilder/vier.jpg) | **Splitscreen auf dem Urnerboden** ![Splitscreen](bilder/splitscreen.jpg) |
| **Gotthard: Barriere in Andermatt** ![Gotthard](bilder/gotthard.jpg) | **Klausen: Urigen** ![Klausen](bilder/klausen.jpg) |
| **Susten: Steingletscher** ![Susten](bilder/susten.jpg) | **Oberalp: Leuchtturm** ![Oberalp](bilder/oberalp.jpg) |
| **Furka: vor dem Belvédère** ![Furka](bilder/furka.jpg) | **Siegerehrung im Alpen-Cup** ![Siegerehrung](bilder/cup.jpg) |
| **Gegenverkehr am Susten** ![Gegenverkehr](bilder/gegenverkehr.jpg) | **Polizei im Einsatz** ![Polizei](bilder/polizei.jpg) |
| **Windräder auf dem Gotthardpass** ![Windpark](bilder/windpark.jpg) | |
| **Nebel für alle vor dir** ![Nebel](bilder/nebel.jpg) | **Zeitfahren mit Geist** ![Geist](bilder/geist.jpg) |

## Steuerung

| | Spieler 1 | Spieler 2 | Controller |
|---|---|---|---|
| Gas | W | ↑ | RT/R2, A/✕ |
| Bremse | S | ↓ | LT/L2, B/○ |
| Lenken | A, D | ←, → | Stick |
| Drift | Leertaste | Shift rechts | RB/R1 |
| Item | E | Enter | X/□ |
| Hupe | Q | Punkt | Y/△ |
| Pause | Esc | Esc | Menu/Options |

Spieler 3 und 4 fahren mit Handy oder Controller. Fehlt das Gerät, übernimmt der Computer. Controller belegen bei drei oder vier Spielern zuerst diese beiden Plätze, damit die Tastatur für die ersten zwei frei bleibt.

Wer driftet, bekommt beim Loslassen einen Boost. Wer hupt, bekommt Platz.

## Aufbau

Das ganze Spiel steckt in `index.html`, die Handy-Steuerung in `controller.html`. Oberflächen, Motor, Geräusche und Musik werden im Browser berechnet, das Spiel lädt keine Bild- oder Audiodateien. Der Ordner `bilder` ist nur für dieses README.

- `F`: Werte fürs Fahrgefühl (Tempo, Lenkung, Drift, Boost)
- `STRECKEN`: Verlauf, Dörfer, Tunnel, Brücken und Verkehr pro Pass
- `FAHRER`: Namen, Farben, Kontrollschilder und Stärken der vier Karts
- `KI`: Stärke der Computergegner
- `HANDY`: Adresse der Handy-Steuerung und Vermittlungsserver
- `STOFF`: Materialien
- `TEILE` und `ABLAUF`: Musik
- `NAME`: Name des Spiels im Menü

Die Grafik hat drei Stufen und schaltet von selbst herunter, wenn das Gerät nicht nachkommt.

Die Kontrollschilder im Spiel sind erfunden.

## Lizenz

[MIT](LICENSE). Verwendet [Three.js](https://threejs.org), [PeerJS](https://peerjs.com) und [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) (alle MIT).
