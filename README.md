<p align="center"><img src="bilder/logo.svg" alt="Kehrenkönig" width="560"></p>

<h1 align="center">Kehrenkönig</h1>

<p align="center">3D-Kartrennen über fünf Alpenpässe, für zwei Spieler im Splitscreen oder allein gegen den Computer.<br>Läuft im Browser und dient als Prototyp für eine spätere Version auf dem Apple TV.</p>

<p align="center"><img src="bilder/klausen.gif" alt="Überholmanöver neben dem Postauto am Klausenpass" width="640"></p>

| Dorfumfahrung in Andermatt | Kopfsteinpflaster in der Tremola |
|---|---|
| ![Zwei Karts im Splitscreen in Andermatt](bilder/gotthard.gif) | ![Kart überholt einen Wohnwagen in der Tremola](bilder/tremola.gif) |

## Starten

`index.html` im Browser öffnen. Es braucht keine Installation, aber eine Internetverbindung: Three.js und die Schriften werden online geladen.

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
| **Splitscreen auf dem Urnerboden** ![Splitscreen](bilder/splitscreen.jpg) | **Gotthard: Barriere in Andermatt** ![Gotthard](bilder/gotthard.jpg) |
| **Klausen: Urigen** ![Klausen](bilder/klausen.jpg) | **Susten: Steingletscher** ![Susten](bilder/susten.jpg) |
| **Furka: vor dem Belvédère** ![Furka](bilder/furka.jpg) | **Oberalp: Leuchtturm** ![Oberalp](bilder/oberalp.jpg) |

## Steuerung

| | Uristier | Murmeli | Controller |
|---|---|---|---|
| Gas | W | ↑ | RT/R2, A/✕ |
| Bremse | S | ↓ | LT/L2, B/○ |
| Lenken | A, D | ←, → | Stick |
| Drift | Leertaste | Shift rechts | RB/R1 |
| Item | E | Enter | X/□ |
| Hupe | Q | Punkt | Y/△ |
| Pause | Esc | Esc | Menu/Options |

Wer driftet, bekommt beim Loslassen einen Boost. Wer hupt, bekommt Platz.

## Aufbau

Das ganze Spiel steckt in `index.html`. Oberflächen, Motor, Geräusche und Musik werden im Browser berechnet, das Spiel lädt keine Bild- oder Audiodateien. Der Ordner `bilder` ist nur für dieses README.

- `F`: Werte fürs Fahrgefühl (Tempo, Lenkung, Drift, Boost)
- `STRECKEN`: Verlauf, Dörfer, Tunnel, Brücken und Verkehr pro Pass
- `STOFF`: Materialien
- `TEILE` und `ABLAUF`: Musik
- `NAME`: Name des Spiels im Menü

Die Grafik hat drei Stufen und schaltet von selbst herunter, wenn das Gerät nicht nachkommt.

Die Kontrollschilder im Spiel sind erfunden.

## Lizenz

[MIT](LICENSE). Verwendet [Three.js](https://threejs.org) (ebenfalls MIT).
