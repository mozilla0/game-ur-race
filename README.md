# Klausen-Kart

3D-Kartrennen über fünf Urner Alpenpässe, für zwei Spieler im Splitscreen oder allein gegen den Computer. Läuft im Browser und dient als Prototyp für eine spätere Version auf dem Apple TV.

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

Das ganze Spiel steckt in `index.html`. Oberflächen, Motor, Geräusche und Musik werden im Browser berechnet, es gibt keine Bild- oder Audiodateien.

- `F`: Werte fürs Fahrgefühl (Tempo, Lenkung, Drift, Boost)
- `STRECKEN`: Verlauf, Dörfer, Tunnel, Brücken und Verkehr pro Pass
- `STOFF`: Materialien
- `TEILE` und `ABLAUF`: Musik
- `NAME`: Name des Spiels im Menü

Die Grafik hat drei Stufen und schaltet von selbst herunter, wenn das Gerät nicht nachkommt.

## Lizenz

[MIT](LICENSE). Verwendet [Three.js](https://threejs.org) (ebenfalls MIT).
