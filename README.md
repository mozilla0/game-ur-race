<p align="center"><img src="bilder/logo.svg" alt="Kehrenkönig" width="560"></p>

<h1 align="center">Kehrenkönig</h1>

<p align="center">3D-Kartrennen über sechs Alpenpässe und durch die Linthebene, dazu freie Fahrt durch die offene Schweiz von Rapperswil bis Airolo und in der alten Nocciolina durch Süditalien und mit dem Boot durch die Kanäle von Venedig. Für bis zu vier Spieler im Splitscreen, online oder allein gegen den Computer. Mit Verkehr, Wetter, Alpabzug und Steinschlag. Das Handy wird auf Wunsch zum Controller.<br>Läuft im Browser und dient als Prototyp für eine spätere Version auf dem Apple TV.</p>

<p align="center"><img src="bilder/klausen.gif" alt="Karts fahren auf der Passstrasse bei Urigen am Klausen" width="640"></p>

| Zu zweit im Splitscreen am Gotthard | Kopfsteinpflaster in der Tremola |
|---|---|
| ![Zwei Karts im Splitscreen, eines wird geblitzt](bilder/gotthard.gif) | ![Uristier und Murmeli fahren durch die Tremola](bilder/tremola.gif) |

## Starten

Am einfachsten online unter [mozilla0.github.io/game-ur-race](https://mozilla0.github.io/game-ur-race/). Es braucht keine Installation. Alles Nötige liegt im Repo, auch Three.js und die Schriften.

Lokal braucht es einen kleinen Webserver, zum Beispiel `python3 -m http.server` im Ordner und dann `http://localhost:8000`. Wer `index.html` direkt öffnet, spielt ohne Aufnahmen und Fototexturen: Der Browser sperrt dann den Zugriff auf die Dateien, und das Spiel nimmt berechnete Klänge und Muster. Three.js lädt es dann aus dem Internet.

## Als App auf Android

**Aus dem Browser:** Die Seite in Chrome öffnen und im Menü unter **Einstellungen** auf **Als App installieren** tippen, oder im Chrome-Menü auf «Zum Startbildschirm hinzufügen». Das Spiel startet dann im Vollbild. Nach dem ersten Start mit Internet läuft es auch offline, die Musik (16 MB) wird dabei im Hintergrund geladen. Neuerungen kommen von selbst.

**Als APK:** `android/bauen.sh` packt das Spiel in eine Android-App (ab Android 8), die ohne Play Store installiert wird und von Anfang an offline läuft. Sie erscheint auch auf Android TV und Google TV, dort braucht es einen Controller oder ein Handy zum Lenken. Was das Skript braucht, steht zuoberst in der Datei. Für ein Update die Zahl bei `versionCode` in `android/AndroidManifest.xml` erhöhen und mit dem gleichen Schlüssel unterschreiben.

Internet brauchen nur das Handy als Controller und Online-Rennen. Die Zurück-Taste macht im Rennen Pause.

## Menü

<img src="bilder/menu.jpg" alt="Startdialog mit den Karten Freie Fahrt, Rennen und Mit Freunden, darunter Startknopf, Garage, Album und Einstellungen" width="640">

Der Startdialog fragt Schritt für Schritt. Zuerst wählst du, was du spielen möchtest, dann wo:

- **Freie Fahrt:** Schweiz, Italien oder Venedig, dazu Herumfahren, Fahnenjagd oder Räuber und Polizist.
- **Rennen:** Einzelrennen, Alpen-Cup oder Zeitfahren und die Strecke.
- **Mit Freunden:** zwei bis vier Spieler am gleichen Bildschirm, ein Raum im Internet oder [Handys als Controller](#handy-als-controller). Danach wählt ihr dort gleich, was ihr spielt: Freie Fahrt, Rennen, Fahnenjagd oder Räuber und Polizist. Unter «Freie Fahrt» und «Rennen» führt auch der Knopf **Mitspieler** dorthin.

Der rote Knopf auf der ersten Seite startet gleich, was du zuletzt gewählt hast. Unter **Anpassen** liegen Startort, Fahrer, Gegner und Wetter. Am unteren Rand führen drei Knöpfe weiter: [Garage](#garage), [Album](#sammelalbum) und **Einstellungen** mit [Kindermodus und Erster Fahrt](#erste-fahrt-und-kindermodus), Ton, Grafik, Tasten und [Geheimcodes](#geheimcodes). Zurück geht es mit dem Pfeil, mit `Esc` oder am Controller mit `B`.

**Laden:** Der Startdialog zeigt nur ein Bild der gewählten Gegend und ist darum schnell bereit. Die Landschaft entsteht erst, wenn du losfährst, ein Balken zeigt, wie weit sie ist. Was überall gleich ist, zum Beispiel die Formen der Tiere und Menschen, bereitet das Spiel schon vor, während du wählst. Das Spiel merkt sich pro Gerät, wie lange die Schritte dauern, damit der Balken gleichmässig läuft.

In der Pause und nach dem Rennen führt **Zum Startbildschirm** zurück an den Anfang, die letzten Einstellungen bleiben dort vorgewählt.

Unten steht die Versionsnummer. Ein Klick darauf zeigt, was in jeder Version neu ist.

## Sprachen

<img src="bilder/sprachen.jpg" alt="Der Startdialog auf Deutsch, Französisch, Italienisch und Englisch" width="100%">

Das Spiel gibt es auf Deutsch, Französisch, Italienisch und Englisch. Beim ersten Mal nimmt es die Sprache des Browsers, bei allen anderen Sprachen Englisch. Umschalten geht jederzeit mit dem Knopf mit der Weltkugel oben rechts im Startdialog oder unter **Einstellungen**, auch in der Pause. Online sieht jeder die Texte in seiner Sprache, und das [Handy als Controller](#handy-als-controller) nimmt die Sprache des Handys. [Geheimwörter](#geheimcodes) gelten auf Deutsch und in der gewählten Sprache.

Das Autoradio spricht die Sprache des Spiels. Ortsnamen, Schilder in der Landschaft und ältere Einträge unter «Was ist neu?» bleiben, wie sie sind.

**Neue Texte:** Im Code stehen alle Texte auf Deutsch. `sprache.js` übersetzt sie erst beim Anzeigen, die Wörterbücher liegen in `sprachen`. Zu einem neuen Text gehört je eine Zeile in `en.js`, `fr.js` und `it.js`, `{}` steht für eine Lücke wie eine Zahl oder einen Namen. `node werkzeug/texte.cjs` meldet, was noch fehlt, ein fehlender Text erscheint deutsch. Was gleich bleiben soll, kommt in `werkzeug/texte-ohne.txt`.

## Erste Fahrt und Kindermodus

<img src="bilder/kindermodus.jpg" alt="Erste Fahrt im Kindermodus: losfahren, zum See fliegen, abtauchen und die Riesen-Ente fotografieren" width="100%">

**Erste Fahrt:** Ab Rapperswil zeigt eine Karte am oberen Rand Schritt für Schritt, welche Taste was macht: fahren, fliegen, auf dem Wasser landen, tauchen, auftauchen, die Riesen-Ente fotografieren und mit der Kanone eine Zielscheibe treffen. Sie nennt die Tasten von Tastatur, Bildschirm, Handy oder Controller, je nachdem, womit man spielt. Jeder Schritt lässt sich überspringen. Wer zum ersten Mal frei fährt, bekommt sie von selbst, danach startet sie über die Kachel im Menü. Beim ersten vollständigen Abschluss gibt es 100 Münzen.

**Kindermodus:** In den **Einstellungen** für jeden Spieler einzeln einschaltbar. So fahren Gross und Klein im Splitscreen zusammen.

- **Lenkhilfe:** Das Auto gibt selbst Gas, bremst vor Kurven und hält beim Schülerlotsen. Wer nicht lenkt, bleibt auf der Strasse und folgt der Route. Wer lenkt, bestimmt selbst.
- **Eine Taste für alles:** Sie macht, was gerade passt: Kanone, Foto, Item, Tauchen, Sprung oder Hupe. Das Bild auf der Taste zeigt es an. Daneben gibt es nur noch Lenken, Bremsen und Fliegen.
- **Unterwegs:** Am Ziel einer Mission, am Bahnhof und an der Seilbahn hält das Auto von selbst an. Der Schlitten bleibt in der Mitte des Wegs.
- **Schonend:** Kinder werden nicht gesucht und kommen nicht ins Gefängnis, ausser als Räuber bei [Räuber und Polizist](#räuber-und-polizist). Im Zeitfahren gelten eigene Bestzeiten.

## Modi

- **Rennen:** allein gegen drei Computergegner (leicht, mittel oder schwer) oder zu zweit bis zu viert im Splitscreen. Das Spiel merkt sich, wie viele zuletzt gefahren sind.
- **Alpen-Cup:** alle sechs Pässe nacheinander mit 10, 7, 5 und 3 Punkten, am Schluss mit Siegerehrung. Die Linthebene ist kein Pass und zählt nicht zum Cup.
- **Zeitfahren:** allein gegen die Uhr. Die beste Fahrt pro Strecke und Fahrzeug wird im Browser gespeichert und fährt beim nächsten Mal als durchsichtiger Geist mit.
- **Freie Fahrt:** ohne Gegner und ohne Uhr durch die offene Schweiz, durch Süditalien oder durch Venedig, allein oder zu viert im Splitscreen. Auch [online zusammen](#freie-fahrt-online).
- **Capture the Flag:** Rot gegen Blau in der freien Fahrt, zwei gegen zwei. Mehr dazu [weiter unten](#capture-the-flag).
- **Räuber und Polizist:** nur online, zu zweit bis zu viert. Einer flieht mit der Beute, die anderen jagen im Polizeiauto oder im eigenen Fahrzeug mit Blaulicht. Mehr dazu [weiter unten](#räuber-und-polizist).
- **Feste Häuser, fällbare Bäume:** An Häusern, Kirchen und Felsen prallt man ab. Bäume brechen, wenn der Schwung reicht: ein dünner ab etwa 18 km/h, ein dicker ab etwa 52 km/h. Im Boost und mit Schild geht es leichter. Beim nächsten Start steht der Wald wieder. In den Rennen stehen Bäume und Häuser hinter der Leitplanke.
- **Neigung am Hang:** Wer quer zum Berg fährt, liegt schräg am Hang. Ab etwa 8° zieht es das Fahrzeug talwärts, bei Schnee und Nässe früher. Im Stand hält es bis etwa 30°.
- **Umkippen (Freie Fahrt):** Ist der Hang neben der Strasse zu steil, hebt das Fahrzeug zuerst zwei Räder. Wer talwärts lenkt, fängt es ab, sonst kippt es um, rollt den Hang hinunter und stellt sich danach von selbst wieder auf. Das Kart kippt ab etwa 37°, Passbus, Bus, Lastwagen und Traktor ab etwa 31°, das Pistenfahrzeug erst ab 40°. Bäume und Häuser halten es auf. Mit Anhänger, auf der ersten Fahrt und bei Computergegnern kippt nichts.

| Fahrer | Stärke | Schwäche |
|---|---|---|
| Uristier | Höchsttempo | Antritt, Lenkung |
| Murmeli | Antritt | leicht weniger Tempo |
| Steinbock | neben der Strasse und am Berg | leicht weniger Tempo |
| Bergfuchs | Lenkung, Drift | neben der Strasse |

## Handy im Spiel

<img src="bilder/natel.jpg" alt="Das Handy mit seinen Apps, die Liste der Aufträge, die Fahrzeuge zum Liefern und der gelieferte Passbus" width="100%">

In der freien Fahrt holst du mit `P` dein Handy hervor (Spieler 2 mit `I`, Controller Steuerkreuz runter halten, zu Fuss View/Create, am Bildschirm der Knopf mit dem Handy). Solange du es in der Hand hast, hält dein Fahrzeug an:

- **Aufträge:** Senn Sepp, Taucherin Nora, die Bergrettung und andere brauchen Hilfe. Annehmen zeigt dir den Weg, oder du springst gleich hin.
- **Nachrichten:** Ab und zu schreibt dir jemand oder ruft an.
- **Fotos:** deine Bilder aus dem Sammelalbum. Das schönste wird zum Hintergrund.
- **Fahrzeuge:** Jedes Fahrzeug aus deiner Garage kommt gratis zu dir, in Venedig die Boote. Zu Fuss rollt es an, im Fahrzeug wird getauscht. Nicht während der Fahndung.
- **Karte und Kamera:** direkt ab dem Handy.

Wer mit dem eigenen Handy spielt, bedient das Handy im Spiel dort zum Antippen.

## Nebenjobs

<img src="bilder/nebenjobs.jpg" alt="Abschleppdienst mit einem Auto am Haken, Pizzakurier in Amalfi, Passbus mit wartenden Leuten und der Rettungsheli am Berg" width="100%">

In der freien Fahrt verdienst du mit fünf Jobs Münzen. Eine Schicht beginnt bei einem blauen Ring, über die Karte (`M`, dort sind es die blauen Nadeln und Knöpfe) oder am [Handy](#handy-im-spiel), ganz egal, wo du gerade bist:

| Job | Aufgabe | Mehr Lohn gibt es |
|---|---|---|
| Taxi | Fahrgäste abholen und ans Ziel bringen | wenn du schnell und ohne Rempler fährst |
| Passbus | vier Halte nach Fahrplan, warten, bis alle eingestiegen sind | wenn du pünktlich bist |
| Pizzakurier | drei Pizzas in der Pizzeria holen und verteilen | solange sie heiss sind |
| Abschleppdienst | Autos mit Panne in die Werkstatt ziehen | wenn keine Beule dazukommt |
| Rettungsheli | Leute am Seil hochziehen und beim H landen | wenn du schnell zurück bist |

- **Ränge:** Jeder Job hat fünf Ränge. Mit jedem steigt der Lohn, zuoberst um 75 %, und zur Beförderung gibt es 40 bis 300 Münzen. Die Sterne stehen auf dem Dachschild.
- **Verlieren kann man nicht:** Wer zu spät kommt oder rempelt, bekommt nur weniger.
- **Fahrzeug:** Der Passbus wird gestellt, dein eigenes Fahrzeug wartet so lange am Strassenrand. Alles andere fährst du mit dem, was du gerade hast.
- **Feierabend** ist, wenn du auf der Karte oder am Handy auf **Feierabend machen** tippst, aussteigst oder an einen anderen Ort springst.
- **Venedig:** Dort geht alles mit dem Boot, und statt des Helikopters fährt das Ambulanzboot.

Im Splitscreen und online hat jeder seinen eigenen Job. Fahrgäste und Pannenautos sieht online nur, wer gerade arbeitet.

## Eigenes Haus

<img src="bilder/haus.jpg" alt="Die Alphütte am Oberalppass mit Unterstand für die Fahrzeuge und der rote Palazzo am Canal Grande bei Tag und bei Nacht" width="100%">

In der freien Fahrt kannst du dir mit Münzen ein Haus kaufen, einmal bezahlt gehört es dir für immer:

| Haus | Wo | Preis | Platz für |
|---|---|---|---|
| Alphütte | beim Oberalppass | 800 Münzen | alle Fahrzeuge aus deiner Garage |
| Palazzo | Venedig, beim Rialto | 1500 Münzen | Speedboot, Gondel und Wassertöff am eigenen Steg |

- **Kaufen:** [Aussteigen](#aussteigen-und-umsteigen), zur Haustür gehen und zweimal `U` drücken (Spieler 2 `J`, am Bildschirm der Knopf mit dem Männchen). Auf der Karte (`M`) ist das Haus weiss, sobald es dir gehört grün.
- **Fahrzeuge:** Was du gerade nicht fährst, steht daheim. Steig ein, und dein bisheriges kommt auf seinen Platz zurück.
- **Schlafen:** An der Haustür wird es mit einem Nickerchen Nacht oder wieder Morgen. Nicht während der Fahndung und nicht online.
- **Zuhause** ist auch ein Startort im Menü und ein Sprungziel auf der Karte.

Dein Haus hält alles aus, auch Bomben. Online sehen alle die Häuser, gekauft wird auf jedem Gerät für sich. Bei Capture the Flag und bei Räuber und Polizist bleibt die Tür zu.

## Aussteigen und umsteigen

<img src="bilder/umsteigen.jpg" alt="Zu Fuss in Altdorf und auf einer Brücke in Venedig, im ausgeliehenen Passbus und in der Gondel auf die Eggberge" width="100%">

In der freien Fahrt steigst du mit `U` aus (Spieler 2 mit `J`, Controller Y/△ halten, am Bildschirm der Knopf mit dem Männchen) und gehst als dein Tier zu Fuss weiter:

- **Zu Fuss:** gehen, rennen, springen und schwimmen, mit Schwimmring. Am Kai in Venedig zieht sich die Figur von selbst hoch. Kommt ein Auto, springt sie zur Seite, verletzt wird niemand.
- **Ausleihen:** Neben einem Fahrzeug nochmals `U`: Autos, Wohnwagen, Lastwagen, Passbusse, Traktoren, Schneepflüge, Velos und Töffs, in Italien Nocciolina, Libellula und Bombo, in Venedig Gondel, Wassertaxi, Lastkahn, Vaporetto, Ambulanz, Wassertöff und Polizeiboot. Jedes fährt sich anders. Der Fahrer steigt aus, macht einen Spruch und spaziert weiter. Wer ein Polizeiboot nimmt, hat einen Fahndungsstern.
- **Eigenes Fahrzeug:** bleibt stehen, bis du zurückkommst. Zu Fuss setzt dich `R` sofort wieder hinein.
- **Zug, Seilbahn, Schlitten:** gehen auch zu Fuss.
- **Nicht möglich** beim Aussteigen: Capture the Flag, Räuber und Polizist, während einer Mission und in der ersten Fahrt.

## Fliegen, surfen, tauchen

<img src="bilder/fliegen.jpg" alt="Nocciolina mit ausgeklapptem Rotor über der Küste bei Tropea" width="640">

In der freien Fahrt verwandelt sich das Auto, in der Schweiz wie in Süditalien (in Venedig wechselt die gleiche Taste das Boot):

- **Kanone und Bomben:** `X` schiesst eine Kanonenkugel genau dorthin, wohin du schaust. Ein Visier zeigt, wo sie einschlägt, und wird rot, wenn du triffst. Zielen musst du selbst, nur die Höhe stellt sich von allein ein. `V` wirft eine Bombe, aus dem Helikopter fällt sie nach unten. Häuser stürzen ein, Fahrzeuge fliegen durch die Luft, dazu Bäume, Felsen, Leitplanken und Schilder. In Venedig trifft es auch Boote, Brücken und den Campanile. Grosse Gebäude brauchen mehrere Treffer. Menschen und Tieren passiert nichts, wer am Steuer sass, schwebt am Fallschirm davon. Beim nächsten Start steht alles wieder.
- **Helikopter:** `C` klappt den Rotor aus, nochmals `C` landet. Vor Hängen und Häusern steigt er von selbst, in Tunneln startet er nicht und auf Dächern landet er nicht.
- **Surfbrett:** Wer in einen See oder ins Meer fährt, surft von selbst weiter. Am Ufer geht es auf Rädern an Land.
- **U-Boot:** `Q` taucht ab, die Leertaste taucht auf. Unten leben Fischschwärme und Wasserpflanzen. Der Seegrund ist dafür tiefer als in den Kartendaten.
- **Wasser:** In allen Schweizer Seen und im Meer spiegeln sich Berge und Häuser. Am flachen Ufer sieht man auf den Grund, weiter draussen wird es dunkel, Bergseen sind heller und türkis. Das Surfbrett zieht eine Bugwelle, der Helikopter wirbelt die Oberfläche auf, in Süditalien laufen Wellen auf den Strand. Auf Stufe «sparsam» spiegelt sich nur der Himmel.

| | |
|---|---|
| **Urnersee bei Sisikon** ![Kart auf dem Surfbrett, die Felswände spiegeln sich im Urnersee](bilder/wasser-urnersee.jpg) | **Strand bei Amalfi** ![Türkises Meer mit Brandung vor Amalfi](bilder/wasser-amalfi.jpg) |
| **Surfen vor Tropea** ![Nocciolina auf einem Surfbrett](bilder/surfen.jpg) | **Tauchen im Meer** ![Nocciolina als U-Boot über dem Meeresgrund](bilder/tauchen.jpg) |

## Missionen und Münzen

<img src="bilder/missionen.jpg" alt="Vier Missionen: Käse auf dem Kart, Wanderer am Seil unter dem Helikopter, Schatztruhe am Seegrund, Gondelfahrt durch Venedig" width="100%">

<img src="bilder/missionen-italien.jpg" alt="Pizza an der Amalfiküste: ein Kunde wartet in Conca dei Marini, daneben liefern zwei Freunde online gemeinsam aus" width="100%">

In der freien Fahrt (ohne Capture the Flag) warten Missionen, in der Schweiz, in Italien und in Venedig, allein, im Splitscreen und online. Goldene Ringe mit Lichtstrahl zeigen den Start, die Karte (`M`) listet alle auf: anwählen und **Mission starten**, oder selbst hinfahren.

- **Käse über den Gotthard:** fünf Laibe von Göschenen über die Passhöhe nach Airolo. Jeder harte Stoss kostet einen Laib. Fliegen gilt nicht.
- **Wanderer retten:** mit dem Helikopter ab Andermatt. Ruhig über dem Wanderer schweben, bis er am Seil oben ist, dann beim H landen. Er sitzt jedes Mal woanders fest.
- **Schatz im Urnersee:** bei Flüelen ins Wasser fahren, abtauchen, Truhe holen, auftauchen. Der Inhalt ist eine Überraschung.
- **Gondelfahrt für zwei:** in Venedig ab Rialto. Wer nirgends anstösst, bekommt mehr Trinkgeld.

- **Pizza an der Amalfiküste:** in Amalfi aufladen und nach Conca dei Marini, Ravello und Minori bringen, Reihenfolge frei. Fliegen gilt nicht, sonst wird die Pizza kalt.
- **Rettung am Götterweg:** hoch über Positano, mit dem Helikopter.
- **Schatz vor Tropea:** vom Strand aus ins Meer und abtauchen.

**Gemeinsam online:** Startet jemand eine Mission, sehen es alle. Auf der Karte (`M`) bringt **Mitmachen** die anderen zum Startplatz. Bei der Pizza teilt ihr euch die Adressen auf. Bei Rettung und Schatz gibt es so viele Wanderer oder Truhen, wie beim Start Spieler in der Nähe sind, höchstens drei. Käse und Gäste lädt jeder selbst. Am Schluss bekommen alle Beteiligten die Münzen auf ihr Gerät, mit 15 extra pro Mitspieler. Es läuft immer eine Mission pro Raum.

Dafür gibt es **Münzen**, dazu einen Tempobonus. Scheitern kann man nicht. Im Splitscreen spielen alle zusammen in das gleiche Konto. Es wird im Browser gespeichert und gilt für dieses Gerät.

## Der grosse Coup

<img src="bilder/coup.jpg" alt="Der grosse Coup: Tante Trudi in Altdorf, Köbi zählt die Löcher im Käse auf dem Dach, Schleichen im Hof der Käserei, Lochomat 3000 auf dem Gotthard" width="100%">

Eine Geschichte in fünf Kapiteln in der Schweizer freien Fahrt: Direktor Löchli hat das Käserezept von Nonna Pina gestohlen. Mit Tante Trudi und Köbi Kabel holst du es zurück, fliehst über den Gotthard und stoppst den Lochomat 3000.

- **Starten:** beim violetten Lichtstrahl oder auf der grossen Karte. Der Stand bleibt gespeichert, geschaffte Kapitel lassen sich wiederholen.
- **Gespräche:** weiter mit der Taste zum Driften, mit Item, Antippen, Controller oder Handy. Bei Antworten wählt Lenken aus.
- **Schleichen:** aus dem gelben Licht der Wächter bleiben, hinter den Käsestapeln ist man sicher. Wer erwischt wird, fängt im Hof neu an, und die Wächter werden jedes Mal müder.
- **Kindermodus:** Die Figur läuft und zielt von selbst, die Wächter lassen viel Zeit, und die Polizei bleibt zuhause.
- **Lohn:** 690 Münzen für alle fünf Kapitel und zum Schluss die Lackierung «Alpkäse».
- Im Splitscreen spielt Spieler 1 die Geschichte, die anderen fahren mit. Online und in Italien gibt es sie nicht.

## Stunts

<img src="bilder/stunts.jpg" alt="Rückwärtssalto mit dem Kart über einem Schweizer Dorf, eine Stuntrampe am Strassenrand und ein Speedboot im Sprung über einem Kanal in Venedig" width="100%">

In der freien Fahrt (auch online, aber nicht bei Capture the Flag, Räuber und Polizist und auf der ersten Fahrt) stehen Rampen am Strassenrand und schwimmen auf den Kanälen: 20 in der Schweiz, 20 in Italien, 8 in Venedig. Die Karte (`M`) zeigt sie in Orange, geschaffte in Grau. Die gelben Pfeile davor geben Schub.

- **In der Luft:** Lenken dreht das Fahrzeug, Leertaste oder Drift macht einen Rückwärtssalto, Bremse einen Vorwärtssalto. Wer rechtzeitig loslässt, landet sauber. Wer kopfüber aufkommt, verliert die Punkte.
- **Zeitlupe:** Allein läuft beim Sprung die ganze Welt langsamer, im Splitscreen nur das springende Fahrzeug, online niemand.
- **Punkte:** für Weite, Drehungen, Salti, saubere Landungen, überflogene Fahrzeuge und knappes Überholen, am Gegenverkehr mehr. Velos und Gondeln zählen nicht, die brauchen Abstand. Stunts kurz nacheinander erhöhen den Faktor bis auf fünf.
- **Münzen:** eine pro 100 Punkte, 20 für jede neue Rampe und 300 für alle Rampen einer Region.
- **Fahrzeuge:** Auch geliehene springen, vom Velo bis zum Passbus. Mit Anhänger und mit dem Vaporetto geht es nicht. Zu Fuss kommt man von vorne auf die Rampe.
- **Kindermodus:** Wer zur Rampe hin lenkt, wird auf ihre Mitte geführt. In der Luft macht die grosse Taste einen Salto.

## Sammelalbum

<img src="bilder/sammelalbum.jpg" alt="Das Sammelalbum mit zwölf Fotos aus Italien, von der faulen Katze bis zur roten Zwiebel" width="100%">

In der freien Fahrt sind in der Schweiz, in Italien und in Venedig je zwölf Motive versteckt, zum Beispiel ein Bernhardiner auf dem Gotthard, ein Seeungeheuer bei der Axenstrasse, ein Riesengelato in Pizzo oder ein Krake vor der Giudecca. Dazu kommen Kühe, Schafe, Rehe, Steinböcke, Wale, Delfine und Enten.

- **Suchen:** Das Album gibt zu jedem Motiv einen Tipp. Ist eines der versteckten Motive nahe, zeigt das Spiel die Entfernung. Rehe und das Murmeltier sind scheu, da hilft langsames Fahren.
- **Fotografieren:** Sobald ein Motiv im Bild ist, erscheint ein Sucherrahmen. `T` drückt ab, beim zweiten Spieler `O`. Je näher, desto mehr Sterne, höchstens drei.
- **Album:** `B` oder **Album** im Menü. Es gilt für alle Spieler am Gerät und bleibt im Browser gespeichert.
- **Münzen:** 15 pro neuem Stern und 300, wenn alle zwölf Motive einer Region im Album sind.

Bei Capture the Flag gibt es keine Fotos.

## Geheimcodes

<img src="bilder/geheimcodes.jpg" alt="Riesige Kühe neben dem Kart, Disco mit Konfetti, ein Riese mit grossem Kopf zu Fuss und ein Kart beim Mondsprung" width="100%">

In der freien Fahrt öffnet `G` oder **Geheimcodes** in den Einstellungen eine Liste mit zwölf Rätseln. Wer das richtige Wort eintippt, schaltet den Code ein. Gross und klein, Umlaute und Leerzeichen spielen keine Rolle.

- **Gefunden ist gefunden:** Ein gelöster Code bleibt im Browser gespeichert und lässt sich danach in der Liste an- und ausschalten, auch mehrere zusammen.
- **Wo sie gelten:** in der freien Fahrt in der Schweiz, in Italien und in Venedig, im Fahrzeug, im Boot und die meisten auch zu Fuss. Nicht im Rennen, im Zeitfahren, bei Capture the Flag, bei Räuber und Polizist und auf der ersten Fahrt.
- **Online:** nur Riesentiere, Grosskopf, Disco und Konfetti, weil sie bloss das eigene Bild ändern.
- **Riese und Zwerg:** Im Tunnel, auf Zug, Seilbahn und Schlitten und mit Anhänger gilt die normale Grösse. Die Stuntrampen werfen auf dem Mond gleich weit wie sonst.
- **Kindermodus:** Mit Mondgravitation springt die grosse Taste.

<details>
<summary>Alle Codes verraten</summary>

| Wort | Wirkung |
|---|---|
| MOND | Mondgravitation, Drift (`Leertaste`) lässt das Fahrzeug springen |
| RIESENKUH | Alle Tiere sind riesig |
| WOLKE | Der Verkehr schwebt über der Strasse |
| ZWERG | Winziges Fahrzeug, schaltet RIESE aus |
| RIESE | Riesiges Fahrzeug, schiebt andere weg, schaltet ZWERG aus |
| BIRNE | Grosse Köpfe |
| RAKETE | Der Turbo hört nicht mehr auf |
| DISCO | Farbiges Licht, Discokugel, alles tanzt |
| KONFETTI | Bunte Schnipsel in der Luft |
| WINTER | Sofort Schnee |
| ENGEL | Die Polizei vergisst dich, wirkt einmal |
| ZNÜNI | Alle Item-Fächer voll, wirkt einmal |

</details>

## Verfolgungsjagd

<img src="bilder/verfolgungsjagd.jpg" alt="Strassensperre am Urnersee, Polizeihelikopter mit Scheinwerfer in der Nacht, Kanalsperre in Venedig und ein Passbus im Gefängnis" width="100%">

Wer in der freien Fahrt zu viel in die Luft sprengt, wird von der Polizei gesucht. Oben stehen die Fahndungssterne, auf der kleinen Karte blinken die Verfolger blau und rot.

- **Sterne:** einer bis fünf, je nach Schaden. Häuser und Polizeiautos zählen am meisten, Bäume am wenigsten. Mehr Sterne heisst mehr und schnellere Verfolger.
- **Sperren:** ab zwei Sternen stehen Streifenwagen und Latten quer auf der Strasse. Durch die Latten kann man durchbrechen, das kostet etwas Tempo.
- **Helikopter:** ab vier Sternen, oder wenn man selbst fliegt oder surft. Nachts sucht er mit dem Scheinwerfer. In Venedig gibt es keinen.
- **Entkommen:** 11 bis 19 Sekunden ausser Sicht bleiben, je nach Sternen. Dann blinken die Sterne. Oder ab ins [Spritzwerk](#spritzwerk). Unter Wasser sieht einen niemand.
- **Erwischt:** wer stehen bleibt und Polizei neben sich hat, sitzt 10 Sekunden im Gefängnis und bekommt 100 Franken Busse pro Stern. In Venedig sind es 50 Euro pro Stern ohne Gefängnis. Münzen kostet es keine.

In Italien fährt die Polizia Limoncello: im schnellen Gelato Turbo und in der kleinen Nocciolina, beide schwarz und gelb. Polizei und Autos sind frei erfunden. In Venedig kommen ihre Boote und Kanalsperren. Solange man gesucht wird, geht kein Sprung auf der Karte. Bei Capture the Flag gibt es keine Fahndung.

<img src="bilder/polizia-limoncello.jpg" alt="Gelato Turbo und Nocciolina der Polizia Limoncello in Tropea, oben am Tag, unten nachts mit Blaulicht und Scheinwerfern" width="100%">

## Spritzwerk

<img src="bilder/spritzwerk.jpg" alt="Spritzwerk bei Schattdorf, ein Passbus kommt pink heraus, Halle in Sorrento und schwimmendes Spritzwerk mit Wassertaxi in Venedig" width="100%">

Wer Fahndungssterne hat, fährt ins Spritzwerk: Tor zu, Farbe drauf, Tor auf, und die Polizei erkennt einen nicht mehr. Das klappt auch, wenn sie gerade zuschaut.

- **Finden:** 25 Hallen in der Schweiz, 18 in Süditalien, 15 schwimmende in Venedig. Ein rosa Pfeil unter den Sternen zeigt zur nächsten, auf beiden Karten sind sie rosa.
- **Preis:** 10 Münzen pro Stern. Wer weniger hat, zahlt, was da ist. Ohne Sterne ist die neue Farbe gratis.
- **Farbe:** gilt bis zum Ende der Fahrt oder bis zur nächsten Wahl in der Garage.
- **Ausgeliehenes:** lässt sich auch umspritzen, vom Velo bis zum Passbus. Mit Anhänger und mit dem Vaporetto passt man nicht hinein.
- **Kindermodus:** Spritzwerk auf der Karte wählen, die letzten Meter lenkt das Auto selbst hinein.
- **Online:** Tor, Nebel und Farbe sehen alle.

Bei Capture the Flag, Räuber und Polizist und in der ersten Fahrt ist es geschlossen.

## Garage

<img src="bilder/garage.jpg" alt="Die Garage mit Passbus, Traktor, Pistenfahrzeug und goldenem Kart auf der Drehscheibe" width="100%">

Im Menü und in der Pause führt **Garage** in den Laden. Antippen zeigt die Ware auf der Drehscheibe und spielt die Hupe vor, bezahlt wird mit den Münzen aus den Missionen.

| Fahrzeug | Münzen | Eigenheit |
|---|---|---|
| Kart | gratis | schnell und wendig |
| Nocciolina | gratis | sehr wendig, etwas langsamer |
| Traktor | 450 | gemütlich auf der Strasse, stark auf der Wiese |
| Passbus | 700 | gross und schwer, mit Vierklanghorn |
| Pistenfahrzeug | 900 | rutscht auf Schnee nicht und pflügt durch jede Verwehung |
| Rutschauto | 150 | federleicht und sehr wendig, die Beine schieben an |
| Badewanne | 400 | ruhig auf der Strasse, mit Schaum, Dusche und Quietschente |
| Fondue-Mobil | 550 | zieht gut an, der Käse blubbert |
| Einhorn-Auto | 750 | schnell, bei Tempo mit Regenbogen |
| Dino-Auto | 850 | stark auf der Wiese, brüllt beim Hupen |

<img src="bilder/spassautos.jpg" alt="Rutschauto, Badewanne, Fondue-Mobil, Einhorn-Auto und Dino-Auto" width="100%">

Dazu kommen zwölf Lackierungen (80 bis 600 Münzen), von Kuhflecken und Alpkäse bis Gold, und dreizehn Hupen (60 bis 320 Münzen), von der Veloglocke bis zum Jodel.

- Gekauftes gehört allen Spielern am Gerät, jeder wählt für sich. Gespeichert wird im Browser.
- In der freien Fahrt gilt die Wahl sofort, in Rennen ab dem nächsten Start. Online sehen die anderen dein Fahrzeug, eingekauft wird vor der Fahrt.
- Gewählt wird direkt vor der Fahrt unter **Fahrzeug**, für jeden Spieler und in allen Spielarten, auch als Gast online und am Handy. In Venedig stehen dort die drei Boote.
- Im Zeitfahren hat jedes Fahrzeug eine eigene Bestzeit und einen eigenen Geist. In Venedig gilt die Lackierung für das Boot.
- Bei Räuber und Polizist sind alle Fahrzeuge gleich schnell. Bei Fahnenjagd und Räuber und Polizist hält auch die Gondel mit.

## Capture the Flag

<img src="bilder/fahnenjagd.jpg" alt="Kart mit erbeuteter blauer Fahne auf dem Heimweg, oben der Punktestand" width="640">

Im Menü unter **Freie Fahrt** wählbar, in der Schweiz, in Italien und in Venedig. Zwei Teams mit je zwei Karts, freie Plätze fährt der Computer. Zu zweit spielt ihr gegeneinander, zu viert zwei gegen zwei im Splitscreen: Spieler 1 und 3 sind Rot, Spieler 2 und 4 Blau. Online geht es genauso, jeder am eigenen Bildschirm: Raum eröffnen, **Capture the Flag** und den Ort wählen, Link verschicken. Der Computer des Gastgebers ist der Schiedsrichter und rechnet auch den Verkehr. Gesprengte Häuser, Brücken, Fahrzeuge und gefällte Bäume sind bei allen gleich. Tiere, Wanderer und Traktoren auf den Feldern sieht jeder für sich.

<img src="bilder/fahnenjagd-online.jpg" width="100%" alt="Capture the Flag online: links der Bildschirm des Gastgebers mit der blauen Fahne, rechts der Bildschirm des Gastes, der ihn verfolgt">

- **Ziel:** Hol die Fahne der anderen und bring sie zu deiner Basis. Drei Fahnen gewinnen. Nach acht Minuten gewinnt, wer führt, bei Gleichstand entscheidet die nächste Fahne.
- **Dieb stoppen:** Wer eine Fahne trägt, ist etwas langsamer und verliert sie, sobald ihn ein Gegner berührt oder er ins Schleudern kommt, zum Beispiel nach einem Treffer mit der Kanone. Das eigene Team trifft man nicht. Ein Schild hält eine Berührung aus.
- **Fahne am Boden:** Das eigene Team bringt sie mit einer Berührung zurück, die Gegner können sie wieder mitnehmen. Nach 20 Sekunden kehrt sie von selbst heim.
- **Orientierung:** Über jeder Fahne steht ein Lichtstrahl. Der Pfeil oben zeigt, was gerade zu tun ist, die Karte zeigt Basen, Fahnen und alle Karts.
- **Helikopter und U-Boot:** Erlaubt, aber nicht mit der Fahne. Wer sie nehmen will, muss zuerst landen.

Rot startet beim gewählten Ort, die blaue Basis steht jedes Mal woanders.

## Offene Schweiz

<img src="bilder/schweiz-axenstrasse.jpg" alt="Kart auf der Axenstrasse bei Sisikon mit Blick auf den Urnersee" width="640">

Ein zusammenhängendes Netz von rund 72 km Strasse im Spiel, ohne Ladepause: Linthebene, Autobahn nach Rapperswil und Pfäffikon, Einsiedeln, Schwyz, Axenstrasse, Gotthard mit Strassentunnel und Passstrasse bis Airolo. Dazu kommen Klausen, Pragel, Sattelegg, Ibergeregg, Oberalp und Furka.

- **Start:** acht Orte zur Auswahl, von Maseltrangen bis zum Gotthardpass.
- **Karte:** `M` öffnet die Übersicht. Einen Ort anklicken, dann die Route anzeigen lassen oder direkt hinspringen. 66 Orte lassen sich entdecken, das Spiel merkt sie sich.
- **Uristier:** Auf dem Nätschen über Andermatt steht Max, der Holzstier vom Schwingfest 2025 in Mollis, in echter Grösse neben den Fahrzeugen (35,5 m lang, 9,8 m breit, 19,9 m hoch). Man kann unter ihm durchfahren.
- **Reusstal:** Von Flüelen bis Göschenen führt neben der A2 auch die Kantonsstrasse durch alle Dörfer: Altdorf, Schattdorf, Erstfeld, Silenen, Amsteg, Intschi, Gurtnellen und Wassen. Links der Reuss liegen Seedorf und Attinghausen, am Klausen Bürglen und Spiringen, und ab Amsteg geht es über Kehren hinauf nach Bristen.
- **Kreisel zum Springen:** Jede Kreiselinsel ist eine runde Schanze mit gelben Pfeilen. Ab rund 30 km/h fliegt man darüber, wenn möglich bis in die Ausfahrt geradeaus. Langsamer rollt man über die Insel. Das gilt auch in Italien, bei Capture the Flag, bei Räuber und Polizist und im Rennen am Gotthard. Auch Busse und Lastwagen springen, nur mit Anhänger bleibt man am Boden.
- **Kreisel und Wegweiser:** An jeder Verzweigung steht eine Tafel mit den Zielen, grün für die Autobahn, blau für alles andere.
- **Abseits der Strasse:** Die Wiese ist befahrbar, sehr steile Hänge nicht. `R` stellt das Kart von Spieler 1 zurück auf die Strasse. Am Kartenrand oder wenn ein Kart feststeckt, geschieht das von selbst.
- **Verkehr:** Auf Landstrassen und Pässen fahren Traktoren, zum Teil mit Heuballen. Auf der Autobahn halten sich Lastwagen rechts und werden von den schnelleren Autos überholt.

Lage und Höhen stammen aus echten Kartendaten, in der Länge etwa 1:6 und in der Höhe 1:5 verkleinert. Kehren sind grösser gezeichnet, damit sie fahrbar bleiben, und Häuser stehen nur ungefähr dort, wo es Siedlungen gibt. Unterführungen gibt es im Spiel nicht: Wo sich Autobahn und Landstrasse in echt kreuzen, laufen sie hier nebeneinander.

| | |
|---|---|
| **Lastwagen auf der Autobahn** ![Kart hinter einem Lastwagen auf der Autobahn](bilder/schweiz-autobahn.jpg) | **Traktor mit Heuballen** ![Kart hinter einem Traktor mit Anhänger](bilder/schweiz-traktor.jpg) |
| **Silenen im Reusstal** ![Kart auf der Kantonsstrasse in Silenen, rechts daneben die Autobahn](bilder/schweiz-reusstal.jpg) | **Wassen** ![Kart auf der Kantonsstrasse in Wassen, links die Autobahn](bilder/schweiz-wassen.jpg) |
| **Furkapass** ![Kart auf der Passstrasse zur Furka](bilder/schweiz-furka.jpg) | **Karte mit Route** ![Übersichtskarte mit Strassennetz und Orten](bilder/schweiz-karte.jpg) |

## Sehenswürdigkeiten

<img src="bilder/sehenswuerdigkeiten.jpg" alt="Telldenkmal in Altdorf, Suworow-Denkmal in der Schöllenen, Kloster Einsiedeln, Schloss Rapperswil, Markusdom und Uhrturm in Venedig" width="100%">

In der freien Fahrt stehen bekannte Bauwerke an ihrem Ort, vereinfacht nachgebaut:

- **Schweiz:** Telldenkmal in Altdorf, Suworow-Denkmal und Teufelsstein in der Schöllenen, Kloster Einsiedeln, Tellskapelle, Schillerstein, Schloss Rapperswil, Rathaus Schwyz, Stadtkirche Glarus, Kirche Wassen, Turm von Hospental und Hotel Belvédère.
- **Süditalien:** Castello Murat in Pizzo, Villa Rufolo in Ravello und der Turm von Cetara.
- **Venedig:** Markusdom, Campanile, Uhrturm, die zwei Säulen, Dogenpalast, Seufzerbrücke, Tor zum Arsenal, Salute, San Giorgio und Redentore.

Beim ersten Besuch erscheint ein kurzer Satz dazu. Die grosse Karte (`M`) zeigt alle, besuchte sind gelb.

## Zug, Seilbahn und Schlitten

<img src="bilder/zug.jpg" alt="Kart auf dem Autowagen im Bahnhof Altdorf, auf dem Zugdach, in der Gondel zu den Eggbergen und als Schlitten auf dem Gemsstock" width="100%">

In der offenen Schweiz kann man mitfahren, allein, im Splitscreen und [online](#freie-fahrt-online). Bahnhöfe und Seilbahnen stehen auf der Karte (`M`), dort gibt es eine Route oder den Sprung direkt hin.

- **Zug:** Fünf Züge pendeln zwischen Flüelen, Altdorf, Schattdorf und Erstfeld, etwa jede Minute kommt einer. Im blauen Lichtstrahl anhalten, dann steht das Fahrzeug auf dem Autowagen. Dort fährt und springt (Leertaste) man weiter, auch auf die Dächer. Wer seitlich hinunterfährt, steigt aus.
- **Aufs Dach springen:** mit dem Helikopter über den Zug fliegen und `C` drücken, oder über eine der drei Rampen «ZUGSPRUNG» neben dem Gleis.
- **Seilbahnen:** Flüelen–Eggberge, Sattel–Hochstuckli mit drehenden Kabinen und Andermatt–Gemsstock. In der Talstation im rosa Lichtstrahl anhalten, die nächste Kabine nimmt einen mit.
- **Schlitten:** Oben bekommt das Fahrzeug Kufen. Die Abfahrt dauert rund eine halbe Minute, mit Buckeln, zwölf Münzen und einer Bestzeit pro Berg, die im Browser gespeichert bleibt. Eine neue Bestzeit gibt 20 Münzen extra.

Züge und Kabinen lassen sich nicht sprengen. Die Linien sind für das Spiel vereinfacht, der Zug fährt einen Rundkurs.

## Leben abseits der Strasse

<img src="bilder/felder.jpg" alt="Schafe auf der Wiese, dahinter Kühe und ein Traktor mit Heuwagen" width="480">

In der freien Fahrt ist auch neben der Strasse etwas los:

- **Wanderer** sind allein oder in kleinen Gruppen unterwegs. Sie winken dir zu und springen zur Seite, wenn du auf sie zufährst. Überfahren kann man sie nicht.
- **Kühe und Schafe** grasen auf den Wiesen, **Rehe** stehen am Waldrand, **Steinböcke** oben an den Pässen (nur in der Schweiz). Kommst du zu nah, flüchten sie.
- **Traktoren** ziehen auf flachen Feldern mit dem Heuwagen ihre Bahnen. Wer hineinfährt, wird gebremst.

Liegt Schnee, bleiben Kühe, Schafe und Traktoren im Stall.

## Italien in der Nocciolina

<img src="bilder/kanone.jpg" alt="Ein gesprengtes Haus in Maseltrangen, Balken fliegen durch die Luft" width="640">

<img src="bilder/baum-faellen.jpg" alt="Nocciolina knickt in Tropea eine Zypresse um" width="640">

<img src="bilder/hangneigung.jpg" alt="Nocciolina liegt bei Amalfi schräg am Hang über dem Meer" width="640">

<img src="bilder/italien-amalfi.jpg" alt="Gelbe Nocciolina auf der Amalfitana bei Positano" width="640">

In der freien Fahrt lässt sich oben zwischen **Schweiz**, **Italien** und **Venedig** wählen. In Italien fahren, solange niemand etwas anderes wählt, alle Spieler die Nocciolina, einen erfundenen Kleinwagen mit Glotzaugen, lachendem Grill, offenem Faltdach, Zweizylinder und eigener Hupe. Sie ist etwas gemütlicher als das Kart.

- **Amalfiküste:** Sorrent, Positano, Amalfi, Ravello, der Valico di Chiunzi und Salerno.
- **Kalabrien:** die Küstenstrasse über Pizzo nach Tropea und Capo Vaticano, dazu die Autobahn A2 bis Cosenza.
- **Bergstrasse:** von Campora San Giovanni die Kehren hinauf über Aiello Calabro nach Grimaldi (Provinz Cosenza).
- **Grimaldi:** Das Strassennetz des Dorfs stammt aus OpenStreetMap und ist fast in Originalgrösse. Dort sind nur 29 Gebäude erfasst, darum hat `werkzeug/italien.py` rund 1100 weitere Häuser entlang der echten Gassen aufgestellt. Wie überall sind die Hauswände fest.
- **Unterwegs:** alte Nocciolinas, Libellulas (Roller mit Flügeln), Bombos (gestreifte Dreiräder mit Zitronen) und blaue Busse. Zikaden zirpen, am Ufer rauscht das Meer.

Ausserhalb von Grimaldi gilt der gleiche Massstab wie in der Schweiz. Die Amalfiküste ist näher an Kalabrien gerückt, damit die Fahrt dazwischen nicht zu lang wird.

| | |
|---|---|
| **Bergstrasse nach Grimaldi** ![Nocciolina in den Kehren bei Aiello Calabro](bilder/italien-bergstrasse.jpg) | **Im Dorf Grimaldi** ![Nocciolina in einer Gasse mit Fensterläden und Balkonen](bilder/italien-grimaldi.jpg) |
| **Bei Tropea** ![Küstenstrasse mit Pinien, Zypressen und Zitronen](bilder/italien-tropea.jpg) | **Karte** ![Übersichtskarte von Tropea bis zur Amalfiküste](bilder/italien-karte.jpg) |

## Venedig im Boot

<img src="bilder/venedig-rialto.jpg" alt="Gondel auf dem Canal Grande vor der Rialtobrücke" width="640">

In Venedig gibt es keine Strassen, gefahren wird auf dem Wasser. Das Boot wählst du im Menü und wechselst es unterwegs mit **C** (zweiter Spieler **N**), mit dem Bootsknopf oder auf dem Handy.

- **Speedboot:** am schnellsten, dafür breit und träge in den Kurven.
- **Gondel:** gemütlich und lautlos. Der Fahrer steht hinten am Ruder, die Drift-Taste gibt einen kräftigen Ruderschlag.
- **Wassertöff:** schmal und wendig, passt durch jeden Seitenkanal.
- **Stadt:** 398 Kanäle, 6061 Häuser und 423 Brücken nach Overture und OpenStreetMap, dazu Rialto, Accademia, Markusplatz mit Campanile, Dogenpalast, Salute, San Giorgio und Redentore. Viele Kanäle und Gassen sind sehr eng, der schmalste Kanal misst im Spiel rund 2,5 Meter.
- **Verkehr:** Gondeln, Wassertaxis, Lastkähne, Vaporetti, Ambulanz und Wassertöffs. Die Polizei kommt im Boot und auf dem Wassertöff. Wer in engen Kanälen rast oder ein Polizeiboot rammt, wird verfolgt: abhängen oder 50 Euro Busse.
- **Wasser:** Häuser, Brücken und nachts die beleuchteten Fenster spiegeln sich, gebrochen von Wellen, die in der Lagune höher sind als im Kanal. Jedes Boot zieht Schaum und eine Bugwelle, die an den Mauern zurückläuft, Bomben schlagen Ringe, Regen tüpfelt die Oberfläche. Auf Stufe «sparsam» spiegelt sich nur der Himmel, auf «mittel» fehlen kleine Dinge im Spiegelbild.
- **Tiere und Hindernisse:** Wale in der Lagune, Delfine, Enten mit Küken, die ausweichen, und Treibholz, das bremst.

| | |
|---|---|
| **Enger Kanal** ![Wassertöff zwischen Hausmauern und Gasse](bilder/venedig-gasse.jpg) | **Polizei** ![Boot der Polizia Limoncello neben dem Speedboot](bilder/venedig-polizei.jpg) |
| **Wal vor San Marco** ![Wal neben einem Polizei-Wassertöff in der Lagune](bilder/venedig-wal.jpg) | **Karte** ![Karte von Venedig mit allen Kanälen](bilder/venedig-karte.jpg) |
| **Nacht am Rialto** ![Gondel bei Nacht, die Fenster spiegeln sich im Canal Grande](bilder/venedig-nacht.jpg) | |

## Freche Sprüche

<img src="bilder/schimpfen.jpg" alt="Gerammtes Auto mit Sprechblase und frechem Spruch in der Bildmitte" width="640">

Wer gerammt wird, ruft aus: Autofahrer, Lastwagen, Passbus, Traktor, Velos, Bootsführer in Venedig, Wanderer und die Gegner. Über dem Fahrzeug erscheint eine Sprechblase, dazu gibt es Gemecker ohne Worte und den passenden Spruch als Meldung. Gegner necken dich ausserdem beim Überholen, und auch Mauern, Bäume und Kühe werden kommentiert. Die Sprüche stehen in `index.html` in den Listen `FRECH`, `SCHIMPF` und `SCHREI`, neue lassen sich dort einfach dazuschreiben.

## Wiederholung

Nach dem Ziel laufen die besten Szenen des Rennens nochmals aus Fernsehkameras: die heftigsten Zusammenstösse, Überholmanöver und die Zieleinfahrt, das Wichtigste in Zeitlupe. Mit Enter, Leertaste, dem Knopf **Überspringen**, dem Controller oder dem Handy geht es direkt zur Rangliste. Dort lässt sich die Wiederholung nochmals ansehen. Online sieht jeder seine eigene Auswahl, im Zeitfahren gibt es keine.

<img src="bilder/wiederholung.gif" alt="Wiederholung: Der Steinbock stösst mit einem Wohnwagen zusammen" width="480">

## Items

Jedes Kart trägt bis zu drei Items, und du entscheidest, welches du wann einsetzt. Die Taste `E` nimmt das gelb umrandete, mit `F` wechselst du zum nächsten, und `1`, `2` und `3` setzen ein Fach direkt ein. Auf dem Bildschirm genügt ein Tipp auf das Fach, auf dem Handy als Controller ist jedes Item eine eigene Taste.

Turbo, Ölfleck, Schild, rollender Käselaib, Alphorn, Nebel, Kanonenkugel und Bombe. Wer hinten liegt, bekommt eher Aufholhilfen. Den Ölfleck erkennst du am Regenbogenschimmer und an der umgekippten Öldose.

## Online spielen

1. Im Menü auf **Mit Freunden** und **Raum eröffnen** klicken, dann den Link oder den Code verschicken.
2. Wer den Link öffnet, ist im Raum. Bis zu vier Spieler, freie Karts fährt der Computer.
3. Der Gastgeber wählt Strecke, Modus und Stärke und startet. Das geht für einzelne Rennen, für den Alpen-Cup, für die [Freie Fahrt](#freie-fahrt-online), für [Capture the Flag](#capture-the-flag) und für [Räuber und Polizist](#räuber-und-polizist).

Jeder Computer rechnet sein eigenes Kart, die Lenkung reagiert deshalb ohne Verzögerung. Verbunden wird direkt über WebRTC, sonst über den gleichen Umweg wie beim Handy. Eine Pause gibt es online nicht. Das Spielfenster muss sichtbar bleiben, vor allem beim Gastgeber: Im Hintergrund bremst der Browser das Spiel.

### Freie Fahrt online

<img src="bilder/freie-fahrt-online.jpg" width="100%" alt="Freie Fahrt online: Namen über den Freunden in Schwyz und Tropea, die Polizei verfolgt einen Passbus, ein Freund auf der Karte">

Raum eröffnen, **Freie Fahrt**, **Frei herumfahren** und den Ort wählen, dann losfahren. Es fahren nur Menschen, ohne Uhr und ohne Computergegner.

- **Später dazukommen:** Wer den Link während der Fahrt öffnet, erscheint neben dem Gastgeber. Wer geht, stört die anderen nicht.
- **Freunde finden:** Über jedem Freund steht sein Name, weiter weg mit Pfeil und Distanz. Auf der Karte (`M`) lässt er sich anklicken: Route anzeigen oder hinspringen.
- **Für alle gleich:** Verkehr, Wetter, gesprengte Häuser und Brücken, Polizei und Fahrzeuge aus der Garage. Tiere, Wanderer und Traktoren auf den Feldern sieht jeder für sich.
- **Sammelalbum und Polizei** gelten auch online, jeder sammelt und flieht für sich. Missionen spielt ihr gemeinsam, siehe [Missionen und Münzen](#missionen-und-münzen). Von den [Geheimcodes](#geheimcodes) wirken nur jene, die das eigene Bild ändern.
- **Ende:** Der Gastgeber beendet die Fahrt für alle im Menü und wählt den nächsten Ort.

### Räuber und Polizist

<img src="bilder/raeuber-und-polizist.jpg" width="100%" alt="Räuber und Polizist online: links der Räuber mit dem Beutesack, rechts das Polizeiauto dicht dahinter, in der Schweiz, in Italien und in Venedig">

Raum eröffnen, **Freie Fahrt**, **Räuber und Polizist** und den Ort wählen. Zwei bis vier Menschen spielen, jeder ist einmal der Räuber.

- **Räuber:** Mit dem Beutesack von Versteck zu Versteck fahren. Pfeil, Lichtstrahl und Route zeigen den Weg. Er hat 7 Sekunden Vorsprung, einen Turbo, einen Schild und einen Ölfleck, und nur er darf schiessen.
- **Polizei:** Im Polizeiauto oder im eigenen Fahrzeug mit Blaulicht, in Venedig im Boot. Der Räuber ist nur aus der Nähe zu sehen und alle paar Sekunden über Funk. Wer dicht an ihm dranbleibt, füllt den roten Balken und fasst ihn. Ein Schild hält das auf.
- **Punkte:** 1 pro Versteck, 2 fürs Entwischen nach 2:20 Minuten, 3 für die Verhaftung und 1 für jeden anderen Polizisten. Jeder Punkt bringt 20 Münzen.
- Fliegen, Tauchen und Springen auf der Karte gelten hier nicht. Wer später dazukommt, fährt bei der Polizei mit und kommt auch noch als Räuber dran.

## Verkehr

In beide Richtungen sind Autos, Wohnwagengespanne, Passbusse, Velos und Töffs unterwegs. Wer hupt, bekommt Platz. Dazu kommt ab und zu ein Polizeiauto mit Blaulicht entgegen oder überholt von hinten, dann heisst es Platz machen.

Wer im Weg steht, lässt sich wegschubsen. Dabei zählt das Gewicht: Velos und Töffs fliegen weit, Autos rutschen zur Seite, Gespanne geben wenig nach und ein Passbus bewegt sich kaum, bremst dafür das eigene Kart stark. Je mehr Tempo, desto stärker der Schubs, mit Turbo oder Schild noch mehr. Danach kehren die Fahrzeuge auf ihre Spur zurück. Nur wer frontal und schnell in einen entgegenkommenden Passbus oder Gespann fährt, dreht sich selbst. Auch die anderen Karts kann man von der Linie drängen.

## Wetter

Im Menü lässt sich unter **Anpassen** das Wetter wählen: Schön, Regen, Nebel, Nacht, Gewitter, Schnee, Schneenacht oder Wechselhaft. Bei **Wechselhaft** ändert sich das Wetter während der Fahrt, mit weichem Übergang. Online gilt die Wahl des Gastgebers, im Zeitfahren ist es immer schön.

- **Regen und Gewitter:** Die Strasse ist rutschig, der Bremsweg länger und die Karts ziehen Gischt hinter sich her. Auch die Computergegner fahren vorsichtiger.
- **Schnee:** Landschaft und Strasse werden nach und nach weiss, die Strasse wird glatt. Schneeverwehungen ragen in die Fahrbahn und bremsen, rot-weisse Stangen markieren sie. Mit Turbo pflügst du hindurch. Nach dem Schneefall taut es wieder.
- **Spuren:** Im Schnee hinterlässt jedes Fahrzeug Spuren, auf der Strasse und daneben, bei Regen und Gewitter braune Spuren in der Wiese. Breite und Abstand passen zum Fahrzeug. Neuer Schnee deckt sie nach ein bis drei Minuten zu, auf der geräumten Spur bleibt nichts zurück.
- **Winterdienst:** Bei Schneefall sind Räumfahrzeuge mit orangem Blinklicht unterwegs, räumen ihre Spur und streuen Salz. Dahinter greift die Strasse wieder, bis sie nach ein bis zwei Minuten zugeschneit ist.
- **Nebel:** Kurven und Gegenverkehr tauchen erst spät auf.
- **Nacht:** Karts und Verkehr fahren mit Licht, in den Häusern brennen die Lampen.

## Alpabzug und Steinschlag

In jedem Rennen zieht irgendwo eine geschmückte Herde mit Treicheln über den Pass. Wer hupt, bekommt etwas mehr Platz. An steilen Stellen warnt eine Tafel mit Blinklicht vor Steinen, die über die Strasse rollen. Der Ort ist jedes Mal ein anderer, online sehen alle dasselbe. Im Zeitfahren ist die Strecke frei.

## Fussgängerstreifen

<img src="bilder/schuelerlotse.jpg" alt="Schülerlotse stoppt den Verkehr, Kinder gehen über den Fussgängerstreifen" width="480">

In den Dörfern gibt es gelbe Fussgängerstreifen mit Schülerlotsen. Tritt der Lotse mit der Kelle auf die Strasse, müssen alle anhalten, bis die Kinder drüben sind. Wer trotzdem durchfährt, sitzt 10 Sekunden im Gefängnis am Strassenrand. Wer beim Heraustreten schon zu nah ist, darf noch durch. Verkehr und Computergegner halten ebenfalls an. Das gilt in allen Rennen und in der freien Fahrt, nur im Zeitfahren bleibt die Strecke frei.

## Musik

Jeder Pass hat ein eigenes Stück, das mit dem Rennen mitgeht. In der Linthebene läuft das Stück vom Oberalp, in Italien und Venedig ein eigenes Schunkelstück im 6/8-Takt mit Akkordeon und Mandoline, das immer voll besetzt spielt. Es besteht aus fünf Spuren, die gleichzeitig laufen:

- Bass und leichte Perkussion sind immer da. Schlagzeug, Gitarren und Melodie kommen dazu, je schneller du fährst.
- Bei Turbo und im Zweikampf setzen Streicher, Bläser und Pauken ein.
- Kurz vor dem Ziel wird das Stück schneller und einen Halbton höher. Wer gewinnt, hört das Alphorn-Finale.

## Autoradio

In der freien Fahrt läuft das Autoradio. Mit `H`, mit einem Tipp auf das Radio-Symbol, mit gehaltenem Steuerkreuz ↑ oder mit **Radio** auf dem Handy schaltest du zum nächsten Sender. Der letzte Sender bleibt gespeichert.

| Sender | Musik | Am Mikrofon |
|---|---|---|
| Radio Kuhglocke | Ländler und Schottisch | Vreni |
| Passrock FM | Rock | Röbi |
| Radio Gelato | Italo-Disco und Schunkelmusik | Gianna |
| Welle Nebelhorn | Ska und Surf | Kapitän Burbero |
| Fahrmusik | das Stück, das mit deinem Tempo mitgeht | niemand |
| Radio aus | nichts, nur der Motor | niemand |

Moderation und Verkehrsmeldungen gibt es auf Deutsch, Französisch, Italienisch und Englisch, je mit eigenen Stimmen. Das Radio nimmt die [Sprache des Spiels](#sprachen), auch wenn du sie unterwegs wechselst. Zwischen den Stücken reden die Moderatoren, auch über Regen, Schnee, Nacht und die Polizei hinter dir. Wer etwas anstellt, hört davon kurz darauf in der Verkehrsmeldung, mit Ort: gesprengte Häuser, gerammte Busse, gefällte Bäume, durchbrochene Sperren, Verfolgungsjagden und Gefängnis. Alles Gesprochene steht auch als Text am Bildschirm. Online hat jedes Gerät sein eigenes Radio. In den Rennen läuft weiterhin die Musik der Strecke.

## Klang

- Gegner, Verkehr, Zug, Polizei und Alpabzug hörst du von dort, wo sie sind. Weiter weg klingen sie dumpfer.
- Beim Vorbeifahren fällt der Ton ab. Bus, Wohnwagengespann, Auto und Töff haben eigene Motoren.
- Asphalt, nasse Strasse, Kies und Kopfsteinpflaster rollen verschieden.
- Im Tunnel hallt es, draussen werfen die Bergwände Hupen, Signale und Unfälle als Echo zurück.
- Bei einem Unfall wird die Musik kurz leiser. Wer im Nebel des Gegners steckt, hört alles gedämpft.

## Handy als Controller

<img src="bilder/handy.jpg" alt="Steuerung auf dem Handy mit Lenkrad, Hupe, Turbo, Bremse und Drift" width="480">

1. Im Menü unter **Mit Freunden** oder **Einstellungen** auf **Handy als Controller** klicken und den QR-Code mit dem Handy scannen. Bis zu vier Handys gehen gleichzeitig, die Anzahl Spieler wächst von selbst mit.
2. Kart wählen und losfahren, zu mehreren oder mit **Allein gegen den Computer**. Allein fährt das Handy, das startet. Strecke, Start und Pause lassen sich auch vom Handy aus bedienen.
3. Gelenkt wird mit dem Daumen oder durch Neigen, Gas gibt das Handy automatisch oder per Taste.

Das Handy vibriert bei Zusammenstössen, auf Kies und Wiese und auf dem Kopfsteinpflaster der Tremola und in Andermatt. Das geht auf Android-Handys, zum Beispiel mit Chrome. Safari auf dem iPhone kennt keine Vibration, dort zuckt bei Stössen stattdessen der Bildschirm. Beides lässt sich auf dem Handy ausschalten.

Eine Website kann ein Handy nicht als Bluetooth-Controller anmelden, deshalb läuft die Verbindung über WebRTC. Am besten sind Handy und Computer im gleichen WLAN. Blockiert eine Firewall oder das WLAN die direkte Verbindung, wechselt das Handy nach ein paar Sekunden von selbst auf einen Umweg über das Internet.

Der QR-Code zeigt auf `controller.html` bei GitHub Pages. Dafür muss Pages im Repo eingeschaltet sein (Settings, Pages, Branch `main`, Ordner `/`). Eine andere Adresse kommt in `HANDY.seite` in `index.html`.

Den Verbindungsaufbau vermittelt der öffentliche Server von [PeerJS](https://peerjs.com). Der Umweg läuft über den öffentlichen MQTT-Server von HiveMQ. Dort laufen nur Spieldaten durch (Lenkung, Tasten, Rang), sie sind dort aber nicht vor Dritten geschützt. Ein eigener MQTT-Server wird in `HANDY.ersatz` und `ERSATZ` eingetragen, leer schaltet den Umweg aus. Ein eigener PeerJS-Server wird in `HANDY.vermittler` (`index.html`) und `VERMITTLER` (`controller.html`) eingetragen.

## Strecken

| Strecke | Von – nach | Besonderes |
|---|---|---|
| Gotthard | Göschenen – Airolo | Teufelsbrücke, Uristier bei Andermatt, Bahnübergang mit Dorfumfahrung, Kreisel, gepflasterte Tremola |
| Klausen | Unterschächen – Linthal | sehr schmale Strasse, Abgrund rechts, Passbusse, Kühe auf dem Urnerboden |
| Susten | Wassen – Innertkirchen | vier Tunnel, Steingletscher, viele Töffs |
| Furka | Realp – Gletsch | Hotel in der Kehre, Rhonegletscher |
| Oberalp | Andermatt – Sedrun | Uristier auf dem Nätschen, Oberalpsee mit Leuchtturm |
| Grimsel | Gletsch – Guttannen | sechs Kehren zum Totensee, Hospiz, zwei Staumauern, Granittunnel |
| Linthebene | Schänis – Rapperswil | Rufi, Maseltrangen, Benken und Tuggen, dann Autobahn mit getrennten Fahrbahnen, Linthkanal, vier Tunnel, Obersee und Schloss Rapperswil |

Auf der Autobahn zwischen Tuggen und Eschenbach fährt der Gegenverkehr hinter der Leitplanke, danach geht es bis Jona auf der Autostrasse mit Gegenverkehr weiter. Der Verkehr ist dort schneller, und Velos hat es keine.

Diese sieben Strecken sind nachempfunden und stark verkleinert. Sie beruhen nicht auf Kartendaten, im Gegensatz zur offenen Schweiz.

### Bilder

| | |
|---|---|
| **Gotthard: Teufelsbrücke** ![Karts vor dem Tunnel bei der Teufelsbrücke](bilder/teufelsbruecke.jpg) | **Gotthard: Kopfsteinpflaster in der Tremola** ![Karts und Verkehr auf dem Pflaster der Tremola](bilder/gotthard.jpg) |
| **Klausen: durch die Alpwiesen** ![Zwei Karts am Klausenpass](bilder/klausen.jpg) | **Susten: beim Steingletscher** ![Kart auf der Fahrt zum Steingletscher](bilder/susten.jpg) |
| **Furka: Gedränge auf der Passhöhe** ![Funken fliegen zwischen zwei Karts an der Furka](bilder/furka.jpg) | **Oberalp: Leuchtturm** ![Kart vor dem Leuchtturm am Oberalp](bilder/oberalp.jpg) |
| **Grimsel: Stausee mit Staumauer** ![Kart am Räterichsboden](bilder/grimsel.jpg) | **Andermatt: Bahnübergang und Dorf** ![Vier Karts vor Andermatt](bilder/andermatt.jpg) |
| **Linthebene: durch Maseltrangen** ![Kart in Maseltrangen](bilder/maseltrangen.jpg) | **Linthebene: Autobahn bei Schmerikon** ![Kart auf der Autobahn mit getrennten Fahrbahnen](bilder/autobahn.jpg) |
| **Regen in der Schöllenen** ![Karts auf nasser Strasse](bilder/regen.jpg) | **Nebel auf dem Urnerboden** ![Karts im Nebel](bilder/nebel.jpg) |
| **Nachtfahrt am Susten** ![Kart mit Licht in der Nacht](bilder/nacht.jpg) | **Gewitter an der Grimsel** ![Karts im Gewitter](bilder/gewitter.jpg) |
| **Schneeverwehung am Gotthard** ![Kart auf verschneiter Strasse vor einer Schneeverwehung](bilder/schnee.jpg) | **Räumfahrzeug in der Schneenacht** ![Räumfahrzeug mit orangem Blinklicht räumt die Strasse](bilder/schneepflug.jpg) |
| **Alpabzug vor dem Hotel Belvédère** ![Geschmückte Kühe zwischen den Karts](bilder/alpabzug.jpg) | **Vom Steinschlag getroffen** ![Kart dreht sich nach einem Steinschlag](bilder/steinschlag.jpg) |
| **Gegenverkehr an der Grimsel** ![Auto mit Wohnwagen kommt entgegen](bilder/gegenverkehr.jpg) | **Polizei im Einsatz** ![Polizeiauto neben einem Kart](bilder/polizei.jpg) |
| **Splitscreen am Klausen** ![Zwei Spieler im Splitscreen](bilder/splitscreen.jpg) | **Zu viert am Oberalp** ![Vier Spieler im Splitscreen](bilder/vier.jpg) |
| **Zeitfahren mit Geist** ![Durchsichtiger Geist neben dem Kart](bilder/geist.jpg) | **Siegerehrung im Alpen-Cup** ![Podest mit vier Karts](bilder/cup.jpg) |

## Steuerung

| | Spieler 1 | Spieler 2 | Controller |
|---|---|---|---|
| Gas | W | ↑ | RT/R2, A/✕ |
| Bremse | S | ↓ | LT/L2, B/○ |
| Lenken | A, D | ←, → | Stick |
| Drift | Leertaste | Shift rechts | RB/R1 |
| Item einsetzen | E | Enter | X/□ |
| Item wählen | F | Komma | Steuerkreuz ↑↓ |
| Item direkt einsetzen | 1, 2, 3 | | |
| Hupe | Q | Punkt | Y/△ |
| Pause | Esc | Esc | Menu/Options |
| Karte (Freie Fahrt) | M | | |
| Zurück auf die Strasse (Freie Fahrt) | R | | |
| Handy (Freie Fahrt) | P | I | Steuerkreuz ↓ halten, zu Fuss View/Create |
| Aussteigen, einsteigen (Freie Fahrt) | U | J | Y/△ halten, zu Fuss Y/△ |
| Zu Fuss: rennen, springen | Q, Leertaste | Punkt, Shift rechts | RT/R2, A/✕ |
| Kanone (Freie Fahrt) | X | L | LB/L1 |
| Bombe (Freie Fahrt) | V | K | Linken Stick drücken |
| Foto (Freie Fahrt) | T | O | Rechten Stick drücken |
| Sammelalbum (Freie Fahrt) | B | | |
| Geheimcodes (Freie Fahrt) | G | | |
| Helikopter ein, landen (Freie Fahrt) | C | N | View/Create |
| Kindermodus: eine Taste für alles | Leertaste | Shift rechts, Enter | A/✕ |
| Kindermodus: fliegen, landen | C | N | Y/△ |
| Aufs Zugdach, vom Zug abheben (Freie Fahrt) | C | N | View/Create |
| Hoch oder Sprung, runter oder abtauchen | Leertaste, Q | Shift rechts, Punkt | RB/R1, Y/△ |

Spieler 3 und 4 fahren mit Handy oder Controller. Fehlt das Gerät, übernimmt der Computer, in der freien Fahrt bleibt das Kart stehen. Controller belegen bei drei oder vier Spielern zuerst diese beiden Plätze, damit die Tastatur für die ersten zwei frei bleibt.

Auf Handy und Tablet gibt es Tasten auf dem Bildschirm: links lenken, rechts Bremse, Drift, Item und Hupe, oben links Pause. In der Luft und auf dem Wasser heissen Drift und Hupe «Hoch» und «Runter», die Taste mit dem Helikopter verwandelt das Auto. Die drei Fächer oben rechts lassen sich direkt antippen. Gas gibt das Kart von selbst.

Wer driftet, bekommt beim Loslassen einen Boost. Wer hupt, bekommt Platz.

## Aufbau

Das ganze Spiel steckt in `index.html`, die Handy-Steuerung in `controller.html`, die Übersetzungen in `sprachen`. Aufnahmen für Motor, Reifen, Verkehr, Umgebung, Hupen, Glocken, Items und Signale liegen in `sounds`, die Fotos für Asphalt, Pflaster, Wiese, Fels, Kies, Himmel, Tannen und Gras in `texturen`. Himmel und Pflanzen bereiten `werkzeug/pflanzen.mjs` und `werkzeug/fotos.py` auf. Die Musik liegt in `musik`, gerechnet wird sie mit den Skripten in `werkzeug`. Hupen, Glocken, Items und Signale schneidet `werkzeug/klaenge.py` aus den Aufnahmen. Auch Rollgeräusch, Kies, Kopfsteinpflaster, Fahrtwind und die Motoren des Verkehrs sind Aufnahmen. Der Browser berechnet nur noch Richtung, Entfernung, Vorbeifahr-Effekt, Tunnelhall und Bergecho sowie Ersatzklänge, falls Dateien fehlen. In `start` liegt pro Strecke und Region ein Standbild, das beim Öffnen zu sehen ist, bis der bewegte Hintergrund läuft. `werkzeug/standbilder.cjs` nimmt die Bilder neu auf. Der Ordner `bilder` ist nur für dieses README. Three.js, PeerJS, der QR-Code und die Schriften liegen in `bibliothek`, `sw.js` hält alles fürs Offline-Spielen bereit und `android` enthält die Android-App. Neue Dateien in `sounds`, `texturen` oder `musik` gehören auch in die Listen in `sw.js`.

- `F`: Werte fürs Fahrgefühl (Tempo, Lenkung, Drift, Boost)
- `STRECKEN`: Verlauf, Dörfer, Tunnel, Brücken, Autobahn und Verkehr pro Strecke
- `SCHWEIZ`, `WELT`, `baueNetz`, `baueKachel`, `weltTakt`, `weltVerkehr`: offene Schweiz. Das Gelände entsteht in Kacheln rund um die Karts, die Daten in `welt` macht `werkzeug/schweiz.py`
- `kindEingabe`, `kindWas`, `kindLenken`, `kindHalt`: Kindermodus. `kindWas` entscheidet, was die eine Taste tut, `kindLenken` ist die Lenkhilfe
- `NATEL`, `KONTAKT`, `NATELTEXT`: Handy im Spiel. `NATEL.anbieter` meldet neue Aufträge an, `NATEL.app` eine neue App, `KONTAKT` sind die Figuren, die sich melden
- `JOBS`, `JTEXT`, `jobStart`, `jobSchluss`, `jobTakt`: Nebenjobs. Ein neuer Job ist ein Eintrag in `JOBS` mit Aufgabe, Rängen und Startort, `k.job` ist gesetzt, solange jemand arbeitet
- `HEIM`, `heim`, `heimPlaetze`, `heimTakt`, `heimDruck`: eigenes Haus. Ein neues Haus ist ein Eintrag in `HEIM` mit Preis, Ort und Modell, `beimHeim` und `vorHeim` halten den Platz davor frei
- `LEIH`, `steigAus`, `steigEin`, `laufeFuss`, `bodenFuss`, `PARKT`, `liefere`: Aussteigen und Umsteigen. `LEIH` hat pro Fahrzeugart Mass, Fahrverhalten und Sitzplatz, `PARKT` sind die abgestellten Fahrzeuge
- `SCHRITTE`, `einstiegStart`: Erste Fahrt. Ein neuer Schritt ist ein Eintrag in `SCHRITTE`
- `ladeBahnen`, `baueBahnen`, `stelleZuege`, `mitfahren`, `zugFahrt`, `seilFahrt`, `schlittenFahrt`: Zug, Seilbahnen und Schlitten. Züge und Kabinen stehen nach der gemeinsamen Uhr, darum sehen online alle dasselbe. `trassenBoden` ebnet den Boden unter Gleis und Schlittelweg ein. Gleis und Wege in `welt/bahn.json` plant `werkzeug/bahn/plan.py`
- `bauPolizei`, `bauLimousine`, `bauNoccioPolizei`: Streifenwagen, in der Schweiz ein Kombi, in Italien Gelato Turbo und Nocciolina der Polizia Limoncello. Bei Räuber und Polizist fährt die Polizei in Italien den Gelato Turbo
- `ITALIEN`, `REGION`, `baueItalWelt`, `italHaeuser`, `italPflanzen`, `bauNoccio`: Italien und die Nocciolina. Die Daten macht `werkzeug/italien.py`, Motor, Hupe, Zikaden und Meer rechnet `werkzeug/nocciolina.py`
- `WASSER`: Wasser in Venedig, in den Seen und im Meer (`see`, `vorSee`; Tiefe aus dem Höhenraster und aus einem Bild des Grundes von oben). Spiegelbild aus einer gespiegelten Kamera, Wellenfeld rund um jeden Spieler auf der Grafikkarte, Schaum und Farbe im Material
- `tierForm`, `neuesTier`, `stelleTier`, `menschForm`, `bauPerson`, `stelleMensch`, `starrerMensch`, `belebe`: Tiere und Menschen mit glatter Haut und Skelett. `belebe` misst einmal pro Bild den Weg und bewegt danach Beine, Arme und Räder. Eine feste Haltung (sitzen, Velo fahren) steht in `p.m.haltung`, Beispiele sind `SITZ`, `STAND` und `TOEFFSITZ`
- `VENEDIG`, `BOOT`, `bootFahrt`, `baueStadt`, `baueBruecken`, `baueWahrzeichen`, `venedigVerkehr`, `jage`, `HOLZ`, `TIERE`: Venedig, die drei Boote, Bootsverkehr, Verfolgungsjagd, Treibholz und Tiere. Die Daten macht `werkzeug/venedig.py`. Ufer und Kanalbreite stehen als Abstandsraster in `welt/venedig.bin`, `sdV(x,z)` liest den Abstand zum Ufer in Metern
- `koerperVon`, `KOLL`, `kollBei`, `prallt`: feste Körper. Häuser werden aus ihren Bauteilen in `fest` abgelesen, neue Gebäude sind darum von selbst fest
- `HANG`, `neigeQuer`, `rutsche`: Neigung quer zum Hang und wie stark es das Fahrzeug talwärts zieht
- `UMKIPP`, `umkippen`, `kippBild`: Umkippen am Steilhang, Grenzwinkel und Höhe pro Fahrzeug. `kippHuelle` sammelt die äussersten Punkte des Fahrzeugs, `steckt` setzt sie auf `sichtBoden`, also genau auf die gezeichneten Dreiecke. `liegt(k)` sagt, ob ein Fahrzeug gerade rollt oder liegt
- `BAUM`, `baumHalt`, `baumMasse`, `knicke`: Baumarten, ab welchem Tempo ein Stamm bricht und wie stark er bremst
- `FRECH`, `SCHIMPF`, `SCHREI`, `rufe`, `schimpfe`: freche Sprüche, Sprechblasen und Gemecker. Alle Texte sind kindertauglich und machen sich über keine Herkunft lustig
- `explodiere`, `einsturz`, `raeumeAb`, `SPRENG`: Bomben, Kanonenkugeln und alles, was davon kaputtgeht
- `MOTIV`, `BAUART`, `ALBUM`, `knipse`: Sammelalbum mit Motiven, Modellen, Standorten und Fotos
- `CODE`, `codeAn`, `codeWirke`, `codeVor`, `codeNach`, `codeBild`, `codeWelt`: Geheimcodes. Ein neuer Code ist ein Eintrag in `CODE`, `codeOrt` sagt, in welchen Fahrten sie gelten
- `KAPITEL`, `coupStart`, `coupTakt`, `rede`: der grosse Coup. Ein Kapitel ist eine Liste von Schritten, `beimCoup` hält den Platz der Käserei frei
- `MALE`, `malKasten`, `stelleMale`, `malTakt`: Sehenswürdigkeiten. Eine neue ist ein Eintrag in `MALE` mit einem Modell, `beimMal` hält ihren Platz frei von Häusern, Bäumen und Rampen
- `spritzOrte`, `spritzTakt`, `umspritzen`: Spritzwerke, `imSpritz` hält ihren Platz frei von Häusern und Bäumen
- `STERNE`, `JAGD`, `tat`, `fahndungTakt`, `stelleSperre`: Verfolgungsjagd mit Fahndungssternen, Verfolgern, Sperren und Helikopter
- `SCHANZE`, `bauSchanze`, `inselHoch`, `schanzenSprung`: Kreiselinseln als Sprungschanzen, Höhe unter den Rädern, Absprung mit Ziel in der Ausfahrt
- `rampen`, `rampenFahrt`, `luftFahrt`, `landen`, `stuntTakt`, `knappVorbei`: Stuntrampen, Flug mit Zeitlupe, Landung, Punkte und Combos. Die Plätze folgen allein aus den Kartendaten
- `CTF`, `fahnenTakt`, `fahnenFahrer`: Capture the Flag mit Basen, Fahnen und Computerfahrern
- `freiNetz`, `freiDazu`, `freiWeg`, `nimmStandWelt`, `zeigeFreunde`: Freie Fahrt online, dazukommen während der Fahrt, Namen über den Freunden
- `raubRichter`, `nimmRaub`, `raubTakt`, `zeigeRaub`, `raubSicht`: Räuber und Polizist online. Der Gastgeber zählt Beute, Verhaftung und Punkte.
- `netzLadeWelt`, `nimmFahnen`, `packeVerkehr`, `fremderVerkehr`, `knalle`: Capture the Flag online, gemeinsamer Verkehr und gemeinsame Zerstörung
- `FORM`, `flieg`, `formBild`, `tauchBlick`: Helikopter, Surfbrett und U-Boot
- `WETTER`: Licht, Nebel, Nässe, Regen und Schnee pro Wetter
- `planeWetter`, `wechsleWetter`, `wetterTakt`: Wetterwechsel während der Fahrt. `ohneSchnee` bei einer Strecke hält den Schnee aus «Wechselhaft» heraus
- `tiefeSpur`, `tiefBoden`, `TIEFB`: Spuren in Schnee und nasser Wiese, Breite pro Fahrzeug
- `SCHNEED`, `glaette`, `raeume`, `WEHEN`, `bauPflug`: Schneedecke, Glätte, geräumte Spuren, Verwehungen und Räumfahrzeuge
- `baueLeben`, `lebenNeu`, `bewegeLeben`: Alpabzug und Steinschlag
- `FELDER`, `WESEN`, `bewegeFelder`: Wanderer, Tiere und Traktoren abseits der Strasse
- `STREIFEN`, `HAFT`, `SCHONFRIST`: Fussgängerstreifen, Dauer der Strafe und wie lange es noch reicht
- `szene`, `filmWahl`, `filmBlick`: Auswahl und Kameras der Wiederholung
- `leib`, `karosse`: Formen für Tiere, Fahrer und Fahrzeuge
- `hautNetz`, `tierForm`, `neuesTier`: Tiere aus einem Guss mit Skelett. `GANG` und `stelleTier` rechnen Schritt, Trab und Galopp von den Füssen her
- `belebe`: misst einmal pro Bild den Weg von Tieren und Fahrzeugen und bewegt danach Beine und Räder. `rad` und `noccioRad` melden ihre Räder selbst an, `backe` gibt ihnen eigene Knochen
- `FAHRER`: Namen, Farben, Kontrollschilder und Stärken der vier Karts
- `KI`: Stärke der Computergegner
- `HANDY`: Adresse der Handy-Steuerung und Vermittlungsserver
- `STOFF`: Materialien
- `STUFE`, `LEITER` und `messe`: Grafikstufen und Automatik
- `NACH`: Nachbearbeitung des Bildes, `TONWERT`: Farblook
- `urtext`, `setz`: der deutsche Text eines Elements, auch wenn es gerade übersetzt ist. Nie `textContent` lesen, um etwas zu vergleichen
- `NEUES`: Versionen und Änderungen, die oberste Nummer steht unten im Startdialog. Bei jeder Veröffentlichung oben ergänzen
- `AUFNAHME` und `MOTORTON`: Tondateien, Schlaufenlänge und Drehzahl der Motoraufnahmen
- `FREMD`: Motorklang und Lautstärke des Verkehrs, `ECHO`: wie stark die Bergwände antworten
- `SENDER`, `STUECK`, `TATEN`, `untat`, `funkTakt`: Autoradio mit Sendern, Stücken und Verkehrsmeldungen. Die Texte stehen in vier Sprachen in `werkzeug/radiotexte.py`. `werkzeug/sprecher.py` macht daraus je Sprache die Aufnahmen und `texte.json` in `radio/de`, `radio/en`, `radio/fr` und `radio/it`
- `MUSIK` und `musikMischung`: Musikstücke und wann welche Spur zu hören ist
- `TEILE` und `ABLAUF`: berechnete Ersatzmusik, falls die Dateien fehlen
- `NAME`: Name des Spiels im Menü

Das Bild sieht aus wie im Film: fotografierter Himmel, ziehende Wolkenschatten, Tannen und Gras aus Fotovorlagen und Schmutz am Lack. Auf den Stufen «hoch» und «ultra» kommen Schatten in Ecken, Leuchten heller Stellen, Sonnenstrahlen, Bewegungsunschärfe und feines Korn dazu. Wer im Betriebssystem weniger Bewegung eingestellt hat, spielt ohne Bewegungsunschärfe.

Die Grafik steht auf «auto»: Das Spiel misst die Bildrate und stellt Schärfe, Schatten, Gras und Nachbearbeitung laufend so ein, dass es flüssig bleibt. Im Menü lässt sich stattdessen eine feste Stufe wählen (ultra, hoch, mittel, sparsam).

Die Kontrollschilder im Spiel sind erfunden.

## Quellen der Aufnahmen und Texturen

Alle ausser der Moderation im Autoradio stehen unter [CC0](https://creativecommons.org/publicdomain/zero/1.0/deed.de) und wurden für das Spiel zugeschnitten und angepasst.

| Datei | Quelle |
|---|---|
| `motor-leerlauf`, `motor-hoch` | [Renault 19 underhood acceleration](https://freesound.org/people/lovretta/sounds/141240/) von lovretta |
| `motor-tief`, `motor-mittel`, `vorbei` | [Car](https://opengameart.org/content/car-1-1) von Yaroslav_Novikov |
| `motor-voll` | [Car acceleration](https://opengameart.org/content/car-acceleration) von mikeask |
| `reifen` | [Spin](https://opengameart.org/content/spin) von Rocha57 |
| `rollen` | [High traffic road sounds](https://opengameart.org/content/high-traffic-road-sounds) von IgnasD |
| `kies` | [01-21 Footsteps, sneakers on gravel and leaves](https://freesound.org/people/MentalSanityOff/sounds/218304/) von MentalSanityOff, [Fotsteg på grus](https://freesound.org/people/Ryding/sounds/94344/) von Ryding und [Different steps](https://opengameart.org/content/different-steps-on-wood-stone-leaves-gravel-and-mud) von TinyWorlds, zu einem durchgehenden Kiesgeräusch übereinandergelegt |
| `pflaster` | Steinschritte aus [Different steps](https://opengameart.org/content/different-steps-on-wood-stone-leaves-gravel-and-mud) von TinyWorlds und [Moving Boulder](https://opengameart.org/content/moving-boulder) von themightyglider, tiefer gespielt, dazu `rollen` |
| `fahrtwind` | [roaring wind](https://freesound.org/people/klangfabrik/sounds/117773/) von klangfabrik |
| `diesel` | [Diesel-drive](https://freesound.org/people/fastson/sounds/243783/) von fastson |
| `toeff` | [Motorbike Idling](https://freesound.org/people/lmbubec/sounds/119455/) von lmbubec |
| `zug` | [Train passing by in the desert](https://freesound.org/people/felix.blume/sounds/136451/) von felix.blume |
| `wind` | [winter wind 01a](https://freesound.org/people/klangfabrik/sounds/117504/) von klangfabrik |
| `voegel` | [general birdsong](https://freesound.org/people/keweldog/sounds/223127/) von keweldog |
| `kuh1` | [ambience-Blaafarveverket](https://freesound.org/people/ra_gun/sounds/81269/) von ra_gun |
| `kuh2` | [Cow mooing in south of France](https://freesound.org/people/felix.blume/sounds/163727/) von felix.blume |
| `hupe` | [car-horn](https://freesound.org/people/krissyeliot/sounds/125520/) von krissyeliot |
| `blech1`, `blech2` | [Metal Impact Sounds](https://opengameart.org/content/metal-impact-sounds) von BMacZero, [Crash Collision](https://opengameart.org/content/crash-collision) und [Metal clang, explosions, zing](https://opengameart.org/content/metal-clang-explosions-zing) von qubodup |
| `baumbruch`, `baumstoss` | [35 wooden cracks/hits/destructions](https://opengameart.org/content/35-wooden-crackshitsdestructions) und [20 rustles (dry leaves)](https://opengameart.org/content/20-rustles-dry-leaves) von qubodup |
| `baumfall` | [Tree Chop, Fall, Thud](https://opengameart.org/content/tree-chop-fall-thud) von kheetor, dazu die beiden Sammlungen von qubodup |
| `schramm` | [Scrapes](https://opengameart.org/content/scrapes) von AntumDeluge |
| `regen` | [AMB Rain Loop 1](https://opengameart.org/content/amb-rain-loop-1) von Kresiek The Furry |
| `donner1`, `donner2` | [Lightening](https://freesound.org/people/chrscrwfrd18/sounds/156999/) und [Thunder](https://freesound.org/people/chrscrwfrd18/sounds/156993/) von chrscrwfrd18 |
| `treichel1` bis `treichel3` | Kuhglocke aus [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums), tiefer gespielt |
| `glocke1`, `glocke2`, `bahn` | [Bell dings/chimes](https://opengameart.org/content/bell-dingschimes) von PWL |
| `alphorn` | Waldhorn aus [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) |
| `passbus`, `start`, `los`, `runde`, `ziel` | Trompete und Pauke aus [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), bei `los` auch die Kuhglocke aus [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums) |
| `sirene` | [car horn 2](https://freesound.org/people/toiletrolltube/sounds/179865/) von toiletrolltube, auf den Schweizer Zweiklang gestimmt |
| `horn0` | [horn](https://freesound.org/people/guitarguy1985/sounds/54086/) von guitarguy1985 |
| `horn1` | [Bicycle Sounds](https://opengameart.org/content/bicycle-sounds) von AntumDeluge |
| `horn2`, `horn3` | [car horn (2)](https://freesound.org/people/toiletrolltube/sounds/175855/) von toiletrolltube und [car horn 4](https://freesound.org/people/toiletrolltube/sounds/179868/) von toiletrolltube |
| `zughorn` | [140619_Bike_06_R](https://freesound.org/people/blaukreuz/sounds/243726/) von blaukreuz, tiefer gespielt |
| `velo` | [Rotating Bicycle Bell](https://opengameart.org/content/rotating-bicycle-bell) von AntumDeluge |
| `kiste`, `schild` | Agogo, Triangel und Glockenbaum aus [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums) |
| `turbo` | [Rocket launch](https://opengameart.org/content/rocket-launch) von qubodup und [Moving Boulder](https://opengameart.org/content/moving-boulder) von themightyglider |
| `schildweg` | [glass-shattering_02](https://freesound.org/people/C_Rogers/sounds/203374/) von C_Rogers |
| `oel` | [40 CC0 water / splash / slime SFX](https://opengameart.org/content/40-cc0-water-splash-slime-sfx) von rubberduck |
| `kaese` | [Bowling Ball Rolling](https://opengameart.org/content/bowling-ball-rolling) von qubodup, dazu die Pauke aus [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) |
| `nebel` | [Steam release sounds](https://opengameart.org/content/steam-release-sounds) von bart |
| `blitz` | [Camera](https://opengameart.org/content/camera) von themightyglider |
| `knall1` bis `knall3` | [Gunshots](https://opengameart.org/content/gunshots) von kurt, tiefer und dumpfer |
| `stein`, `rumpeln` | [Breaking Rock](https://opengameart.org/content/breaking-rock) von themightyglider, [Stone Door](https://opengameart.org/content/stone-door) von bonebrah |
| `radio/*/*.mp3`: Moderation | künstliche Stimmen. Deutsch und Französisch (Männer) aus [Coqui TTS](https://github.com/coqui-ai/TTS): Modell `thorsten` (Apache 2.0, Aufnahmen [Thorsten-Voice](https://github.com/thorstenMueller/Thorsten-Voice), CC0) und Modelle `css10` (BSD, Aufnahmen aus [LibriVox](https://librivox.org), gemeinfrei). Englisch, Italienisch und Französisch (Vreni, Gianna): [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0) |
| Musik: Bläser, Streicher, Klarinette, Pauken | [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) von Versilian Studios |
| Musik: Schlagzeug | [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums) von Versilian Studios und Karoryfer Samples |
| Musik: Gitarren, Bass | [Black And Green Guitars](https://github.com/sfzinstruments/karoryfer.black-and-green-guitars), [Black And Blue Basses](https://github.com/sfzinstruments/karoryfer.black-and-blue-basses) von Karoryfer Samples |
| `noccio-1` bis `noccio-4`, `noccio-start`, `noccio-hupe`, `zikaden`, `meer` | berechnet mit `werkzeug/nocciolina.py`, keine Aufnahme |
| Musik Italien: Akkordeon, Mandoline, Gitarre, Kontrabass | berechnet mit `werkzeug/musik.py`, keine Aufnahme |
| Musik: Zither | [Hungarian Zither](https://github.com/sfzinstruments/hungarian_zither) |
| `asphalt`, `fels`, `kies`, `pflaster` | [Poly Haven](https://polyhaven.com): Tarred Gravel, Rock Boulder Dry, Gray Rocks, Cobblestone Square |
| `wiese` | [ambientCG](https://ambientcg.com): Grass004 |
| `himmel-schoen`, `himmel-grau` | [Poly Haven: kloofendal_48d_partly_cloudy_puresky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) und [Poly Haven: kloofendal_overcast_puresky](https://polyhaven.com/a/kloofendal_overcast_puresky) |
| `tannen`, `tannen-richtung` | [Poly Haven: fir_sapling_medium](https://polyhaven.com/a/fir_sapling_medium), als Bild aus drei Richtungen |
| `gras`, `gras-richtung` | [Poly Haven: grass_medium_01](https://polyhaven.com/a/grass_medium_01), als Bild |

## Quellen der Karte

Die Dateien im Ordner `welt` sind aus offenen Daten berechnet und stehen nicht unter MIT:

- **Strassen, Seen, Wald und Siedlungen:** © [OpenStreetMap](https://www.openstreetmap.org/copyright)-Mitwirkende, bezogen über [Overture Maps](https://overturemaps.org). `welt/strassen.json`, `welt/gelaende.bin`, `welt/italien.json`, `welt/italien.bin`, `welt/venedig.json` und `welt/venedig.bin` stehen deshalb unter der [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- **Höhen:** [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) von Mapzen auf AWS, darin EU-DEM: hergestellt mit Copernicus-Daten und -Informationen, finanziert durch die Europäische Union.

## Lizenz

[MIT](LICENSE), ausser dem Ordner `welt` (ODbL, siehe oben). Verwendet [Three.js](https://threejs.org), [PeerJS](https://peerjs.com) und [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) (alle MIT), dazu die Schriften [Lilita One](https://fonts.google.com/specimen/Lilita+One) und [Nunito](https://fonts.google.com/specimen/Nunito) (SIL Open Font License). Die Lizenztexte stehen in `bibliothek/LIZENZEN.txt`.
