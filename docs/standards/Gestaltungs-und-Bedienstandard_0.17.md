# Gemeinsamer Gestaltungs- und Bedienstandard

**Fassung 0.17 · 2. Januar 2027**

Diese Fassung gilt für die elf bestehenden GUI-Programme, Wanda DDD und AnaglyphBatch 1.1. Die Regeln gelten ab dem ersten privaten Teststand, soweit die jeweilige Funktion vorhanden ist. Für AnaglyphBatch gelten die Regeln zu Dateien, Sprache, Dokumentation, Verarbeitung, Ordnern, Paketbau und Prüfung. Alle Regeln zu grafischen Bedienelementen und Fenstern entfallen dort. Die Regeln beschreiben das Ziel. Als Nachweis gelten nur tatsächlich ausgeführte Prüfungen am jeweiligen Stand.

[Startgeschwindigkeit](#startgeschwindigkeit-und-bedienbarkeit) · [Feldhöhen und Breiten](#gemeinsame-maße-bei-100-) · [Kästchen und Listen](#kästchen-und-verzweigte-listen) · [Tooltips](#tooltips) · [Abbruch](#abbruch-und-leerlauf) · [Status und Fortschritt](#status-und-fortschritt)

Die seit Fassung 0.9 geltende Kopfzeile nutzt die freie Breite im Fensterkopf für die Programmbeschreibung. Das schafft Platz für Vorschau und Bedienung. In schmalen Seitenleisten bleibt die zweite Zeile erhalten. Die Regeln für Farben und Mausrad aus Fassung 0.8 gelten weiter.

[Farben und Mausrad](#farben-und-mausrad) · [Programmtitel und Untertitel](#programmtitel-und-untertitel) · [Schriftgrößen und Ausnahmen](#schriftgrößen-und-ausnahmen) · [Statusbereich von StereoFine](#geschützter-statusbereich-von-stereofine) · [Vergleich der elf Programme](#auswirkungen-auf-die-elf-programme) · [Prüfung](#prüfung-vor-einer-schriftumstellung)

Diese Markdown-Fassung ist die zentrale Referenz für die Programmreihe. Ältere Abbildungen dokumentieren die damalige Gestaltung. Die verbindlichen Zustände stehen hier im Text. Die Nummer des Standards ist unabhängig von den Programmversionen.

## 1. Gestaltungs- und Bedienstandard

Für alle grafischen Programme gelten dieselben Regeln für Hover und Tastaturfokus. Bewertungsgrundlage ist der jeweilige Entwicklungsstand. Ausgelieferte Versionen behalten ihre bisherige Gestaltung.

> **Leitlinie**
> Gleiche Bedienelemente reagieren in allen Programmen gleich. Die Aufgabe entscheidet über die Fensteraufteilung, den Platz für die Vorschau und die Funktion der Tastenkürzel. Für jede Abweichung benennen wir die konkrete Funktion, die sie schützt, und den Prüffall, an dem sich der Vorteil zeigt.

### Vereinbarungen anwenden

Verbindlich ist das vereinbarte Ergebnis. Für eine vorhandene Funktion zuerst die passende Umsetzung der Programmreihe heranziehen. Wiederkehrendes Verhalten gehört in den gemeinsamen Baustein. Eine Besonderheit der Aufgabe kann eine andere technische Lösung erfordern. Ändert sie das vereinbarte Ergebnis, die Abweichung vor der Umsetzung begründen und abstimmen.

Bei einer Korrektur die Ursache im zuständigen Baustein beheben und den tatsächlichen Arbeitsablauf im vorgesehenen Paket nachvollziehen. Vorhandene Nachweise nutzen. Eine zusätzliche Prüfung ist nur sinnvoll, wenn sie einen bisher unentdeckten Fehler zuverlässig erkennbar macht. Internes Prüfmaterial bleibt von den nutzbaren Programmpaketen getrennt.

### Was überall gelten soll

| Bereich | Gemeinsame Regel |
| --- | --- |
| Fensterstart | Schon das erste sichtbare Bild zeigt die endgültige Anordnung. Auch nach dem Laden von Modellen, Vorschaubildern oder längeren Texten bleiben die Bedienelemente an ihrem Platz. |
| Platzbedarf | Bei Full HD und 100 % passen die regulären Einstellungen in den Arbeitsbereich. Bewusst scrollbare Seitenleisten, Listen, Textfelder und längere Inhalte bleiben erhalten. |
| Bedienung | Tab verschiebt den Fokus. Hover verändert nur die Darstellung. Ein goldener Haken kennzeichnet im Auswahlmenü den tatsächlich gesetzten Wert. |
| Gestaltung | Dunkle Flächen, eckige Buttons, goldene Akzente und ein roter Abbruch laufender Vorgänge. Ein Wechsel des Zustands verändert keine Außenmaße. |
| Bestandsschutz | Fachfunktionen, Eingabefolgen, gespeicherte Werte, Bilder, Symbole, Töne, Ausgabeziele und Verarbeitung bleiben erhalten. Die Oberfläche legt keine neuen Dateiformate oder Modellregeln fest. |

### Verbindliche Entscheidungen und Richtwerte

**Regeln** benennen das gewünschte Ergebnis. **Richtwerte** dienen dem Vergleich und sind erst nach einer Prüfung am fertigen Programm belastbar. **Ausnahmen** gelten nur für die genannte Funktion. Alle anderen Regeln bleiben anwendbar.

Diese Fassung ersetzt die früheren gemeinsamen Stereo-Gestaltungsregeln. Die Muster sind schematisch. Der Versionsplan steht in Abschnitt 12.

### Wegweiser

| Abschnitte | Inhalt |
| --- | --- |
| 2 – 3 | Fensterstart, Platzbedarf, Startmaße und Scrollbereiche |
| 4 – 6 | Farben und Buttons, Menüs und Listen, Schriftgrößen und Ausnahmen, Tastatur, Dialoge und laufende Aufträge |
| 7 – 8 | Ausnahmen für jedes Programm und besondere Funktionen der Prompt-Menüs |
| 9 | Prüfkriterien für die spätere Abnahme und offene Maße |
| 10 – 12 | Rote Buttons, Umsetzung, Versionsplan und abschließende GUI-Bewertung |

## 2. Ein ruhiger Fensterstart

Die Ausgangsposition eines Hauptfensters bestimmt das Betriebssystem. Die Anwendung speichert sie nicht über das Programmende hinaus. Unter Windows gilt zusätzlich die Sichtbarkeitsprüfung in Abschnitt 3. Minimieren, Maximieren und Wiederherstellen bleiben beim Fenstersystem.

### Reihenfolge bis zur ersten sichtbaren Ansicht

| Schritt | Erwartetes Verhalten |
| --- | --- |
| 1  Platz ermitteln | Arbeitsfläche des Zielmonitors, Anzeigeskalierung, Fensterrahmen und Titelleiste berücksichtigen. Bei internen Fenstern die letzte Lage der laufenden Sitzung auf Erreichbarkeit prüfen. |
| 2  Inhalt vorbereiten | Sprache, Schrift, Symbol, Farben, gespeicherte Einstellungen und abhängige Felder setzen. Für lange Modellnamen, wechselnde Aktionen und Statusmeldungen vorab Platz reservieren. |
| 3  Unsichtbar aufbauen | Bedienelemente anordnen, ihren tatsächlichen Platzbedarf messen und die Scrollleisten festlegen. Falls das Fenstersystem erst beim Öffnen endgültige Maße liefert, diesen Schritt verdeckt abschließen. |
| 4  Einmal anzeigen | Titelleiste, Symbol, Rahmen und Inhalt zusammen zeigen. Kein weißer Zwischenzustand, kein Miniaturfenster und kein sichtbares Nachskalieren. Die Oberfläche ist beim Erscheinen bedienbar. |
| 5  Daten ergänzen | Vorschau, Modellprüfung und Fortschritt dürfen nachladen. Inhalte nur in den reservierten Flächen aktualisieren. Veraltete Ergebnisse dürfen die aktuelle Auswahl nicht überschreiben. |

### Wenn Größe oder Inhalt wechseln

**Modell, Sprache, Verfahren.** Zusammengehörige Felder aktualisieren sich in einem Schritt. Ein langer Gerätename verschiebt keine Aktionsleiste. Das erstmalige Erscheinen einer Scrollleiste verkleinert die Vorschau nicht nachträglich.

**Fenstergröße und Monitor.** Nach Verschieben auf einen anders skalierten Bildschirm die Maße für diesen Monitor neu bestimmen. Fensterrahmen und Schließfläche bleiben erreichbar. Bei Rückkehr aus dem Vollbild die vorige Ansicht wiederherstellen.

**Interne Fenster.** Verschiebbare Programmfenster und Dialoge beim ersten Öffnen über dem aufrufenden Fenster zentrieren. Die letzte gültige Position je Fensterart innerhalb der Sitzung behalten, auch nach Abbrechen, Escape und Schließen über die Titelleiste. Nach dem Programmende verwerfen. Negative Koordinaten auf weiteren Monitoren berücksichtigen. Passt das Fenster nach einem Monitor- oder Skalierungswechsel nicht mehr, über dem Aufrufer neu zentrieren. Menüs, Tooltips und Vollbildansichten behalten ihre eigene Platzierung. Die Titelleiste ist, soweit das System es unterstützt, dunkel mit heller Schrift und Programmsymbol. Native Dateidialoge behalten das Verhalten des Betriebssystems.

**Beispiele.** Beim ersten Öffnen der PNG-Auswahl, der Modelldownloads und der Warteschlange stehen Kopfzeile, Listen und Buttons bereits an ihrer endgültigen Position. Beim Wiederöffnen bleibt eine vorher gewählte, gültige Fensterposition erhalten.

> **Kriterium für die spätere Prüfung**
> Vom ersten sichtbaren Bild bis nach dem Laden bleiben die Kanten von Fenster, Seitenleiste, Vorschau, Status und Aktionszeile stabil. Eine feste Wartezeit allein belegt das nicht. Die Plattformen dürfen den Aufbau technisch unterschiedlich lösen.

### Startgeschwindigkeit und Bedienbarkeit

**Ziel.** Der erste sichtbare Zustand muss stabil und bedienbar sein. Eine frühe leere Fensterhülle, gesperrte Eingaben oder später nachspringende Bedienelemente gelten als Fehler. Die Startzeit beschreibt den Weg vom Prozessaufruf bis zum ersten sichtbaren Hauptfenster. Sie erfasst weder eine Modellberechnung noch den vollständigen Bildaufbau. Diese Vorgänge getrennt beurteilen.

**Vergleichbare Messungen.** Programm, Version, Testart, Plattform, Archiv, Prüfsummen, Reihenfolge, Skalierung und Zustand der Einstellungen festhalten. Nur dasselbe Paket im gleichen Testablauf vergleichen. Messfassungen und reguläre Pakete, verschiedene Plattformen, Start mit und ohne Profil sowie passive Beobachtung und sofortige Tastatureingabe getrennt halten. Frühere Einzelwerte bleiben als Orientierung erhalten. Neue Vergleichsreihen nach Prüfung festschreiben. Keine automatische Anhebung bei einem langsamen Lauf.

**Windows-Paketprüfung der elf grafischen Programme.** Zuerst eine eigene vollständige Eingangsreihe einschließlich des allerersten Aufrufs protokollieren. Dieser Aufruf kann zusätzliche Systemarbeit verursachen. Ein leerer Systemcache ist damit nicht belegt. Danach drei weitere Reihen am selben Paket mit derselben Reihenfolge messen. Für jede Kombination aus 100, 125 oder 150 Prozent und Start ohne oder mit Einstellungen den mittleren der drei sortierten Werte (Median) ausweisen. Auch bei unauffälligen Zeiten alle Kontrollmessungen durchführen. Kein einzelnes Ergebnis streichen oder durch einen Neubau ersetzen. Bei wiederholt langsamen allerersten Aufrufen die separaten Eingangsreihen auf unabhängigen Testrechnern vergleichen.

| Beobachtung | Auswertung |
|---|---|
| Einzelner langsamer Start | Warnung mit Messwert und Vergleichswert. Die drei Kontrollmessungen auswerten. Ein einzelner Zeitwert allein sperrt das Paket nicht. |
| Historischer Richtwert | Frühere Startzeit zuzüglich des größeren Werts aus einer Sekunde und 65 Prozent. Bei abweichender Messmethode oder Startreihenfolge nur als Hinweis verwenden. Beim allerersten Aufruf ohne gleichartige Vergleichsreihe nur die allgemeine Zeitschwelle anwenden. |
| Wiederholte Überschreitung | Liegt der Median über dem Richtwert, die Ursache untersuchen. Für gleichartig erhobene und festgeschriebene Vergleichsmediane gilt derselbe Zuschlag. Ein Überschreiten dieser Grenze oder der allgemeinen Schwelle von fünf Sekunden im Median hält die Prüfung bis zur Klärung an. |
| Begründete Ausnahme | Nur für das betroffene Programm, die geprüfte Version, Testart, Skalierung und Profilvariante. Technische Ursache, Messnachweis und abweichenden Sekundenwert dokumentieren und bei Versionswechsel neu prüfen. Die Ausnahme gilt ausschließlich für die Startdauer. |
| Fehler in einem einzelnen Versuch | Fehlende oder widersprüchliche Messungen, Hänger, Fokusverlust, falsche Geometrie, fehlende Eingabereaktion oder fehlerhaftes Beenden bleiben Fehler. Kein Median kann sie aufheben. |

Die Windows-Prüfung lässt für die Antwort auf eine Fensternachricht höchstens 350 ms zu. Die erste erfolgreiche Rückmeldung muss innerhalb von 500 ms nach Sichtbarkeit vorliegen. Wo Tab geprüft wird, muss die sichtbare Reaktion innerhalb von 750 ms erfolgen. Die Zeitlimits für einen ausbleibenden Start und für blockierte Prozesse bleiben bestehen. Diese Werte betreffen den Testaufbau. Sie geben keine garantierte Startzeit auf jedem Rechner vor.

Bei Linux und macOS die jeweiligen nativen Funktionsprüfungen und Zeitlimits zum Erkennen blockierter Abläufe beibehalten. Windows-Zeiten nicht auf andere Systeme übertragen. Für AnaglyphBatch gelten die Prüfungen der Kommandozeilenabläufe. Bei allen Programmen Qualität, Bedienbarkeit, Verarbeitung und Zuverlässigkeit vor einer bloßen Verkürzung der Messzeit schützen.

## 3. Fenstergrößen und Scrollbereiche

### Verbindliche Korrekturen zur Windows-Prüfung

Bei 1920 × 1080 und 100, 125 sowie 150 % muss die Fenstergröße einschließlich Titelleiste, Menü und Aktionsleiste in die Arbeitsfläche passen. Windows-Koordinaten und GUI-Skalierung nur einmal umrechnen.

**Normale Hauptfenster unter Windows.** Vor dem ersten sichtbaren Bild die vom System gewählte Position, die endgültige Außenkontur einschließlich Titelleiste und die Arbeitsfläche des betreffenden Monitors prüfen. Taskleiste, unterschiedliche Skalierungen und negative Bildschirmkoordinaten berücksichtigen. Vollständig passende Fenster unverändert lassen. Nur bei Überstand pro Achse um das notwendige Minimum verschieben. Nur übergroße Abmessungen verkleinern. Keine pauschale Zentrierung, nachträgliche Korrektur, Änderung des Fokus oder der Fensterreihenfolge. Spätere Benutzeraktionen haben Vorrang. Beim Erststart und Neustart sind Überstand, Flackern und ein zweiter sichtbarer Aufbau Prüffehler. Die Prüfung darf die Startposition nicht selbst verändern.

**Interne Fenster und Dialoge.** Beim ersten Öffnen am zugehörigen Fenster zentrieren. Beim erneuten Öffnen innerhalb derselben Sitzung die letzte gültige Position beibehalten. In beiden Fällen sicherstellen, dass das gesamte Fenster in der nutzbaren Arbeitsfläche liegt. Die Taskleiste darf keine Aktion verdecken. Ein Überstand bleibt ein Prüffehler.

Die Linien einer scrollbaren Seitenleiste stehen fest oberhalb und unterhalb des beweglichen Inhalts. Dazwischen muss mindestens eine vollständige Bedienzeile mit Platz für den Fokus bleiben. Ist die feste Fußleiste zu hoch, zuerst ihre Abstände anpassen oder nachrangige Einstellungen in den scrollbaren Mittelteil verlegen. Hauptaktionen und Hilfe bleiben erreichbar. Bei geteilten Ansichten zuerst Platz für die festen Bedienelemente reservieren.

Ein ausgewählter Menüeintrag erhält lesbare Schrift und einen goldenen Haken auf kontrastierendem Grund. Farbe und Hintergrund der Auswahl dürfen sich nicht gegenseitig verdecken. Bei Gerätenamen auch die geschlossene Auswahl mit tatsächlicher Schriftbreite prüfen.

Ausgangspunkt sind 1920 × 1080 bei 100 % Skalierung. Die Tabelle nennt Vorschläge für die nutzbare Fensterfläche in logischen Einheiten. Das ganze Fenster muss einschließlich Rahmen auf die tatsächliche Arbeitsfläche passen.

| Programm | Startmaß | Aufteilung und begründete Ausnahme |
| --- | --- | --- |
| StereoFine | 1400 × 860 | Seitenleiste 340. Die 10 zusätzlichen Einheiten gegenüber 850 kommen dem scrollbaren Mittelteil zugute. |
| AnaChroma | 1400 × 860 | Seitenleiste 340 wie in StereoFine. Die zusätzliche Breite kommt der Anaglyphenvorschau zugute. |
| Freeda | 1400 × 860 | Seitenleiste 390 für Gestaltung, Rahmen und Beschriftung. Die Einstellungen bleiben scrollbar. |
| RestoRenate | 1280 × 860 | Feste Einstellspalte nach Textbreite. Vergleich und Navigation bleiben vollständig sichtbar. |
| Dreamhild | 1280 × 860 als Ausgangsgröße | Höchsten regulären Modus vor dem Anzeigen berücksichtigen. 1440 × 976 dient ausschließlich als Vergleichswert. Details in Abschnitt 7. |
| DepthTricia | 1280 × 880 | Drei Spalten. Nur bei Platzmangel scrollt der mittlere Fensterbereich mit den drei Spalten. |
| SplatTricia | 1280 × 880 | Drei Spalten wie bei DepthTricia. Eine Mindesthöhe von 880 darf die Fußleiste nicht aus dem Bildschirm schieben. |
| Wigglinde | bis 820 × 650 | Kompakte Zeilen. Diagnose, Start und Abbruch bleiben gemeinsam sichtbar. |
| TransCora | Basis 860 × 860 | Normale Einstellungen beider Reiter ohne Scrollen. Erweiterte Optionen dürfen intern scrollen. |
| Scalerina | Basis 860 × 640 | Zusätzliche Höhe nutzt die Ergebnisliste. Vorschau, Zeitachse und Aktionszeile bleiben erreichbar. |
| DiaDoris | bis 1480 × 980 | Vorschau und Spuren verstellbar, Ausgangsgewicht 3 zu 2. Die untere Aktionszeile bleibt im Bild. |

**Mindestgröße.** Alle regulären Eingaben und Aktionen bleiben erreichbar. Untergrenzen an die Arbeitsfläche anpassen. Kleinere, weiterhin bedienbare Fenster zulassen.

**Scrollbare Seitenleisten.** Oben und unten begrenzt je eine feste, feine Linie den scrollbaren Mittelteil. Beide bleiben auch ohne sichtbaren Scrollbalken stehen. Vorbild ist StereoFine mit einer Linie in #333333, einen logischen Pixel stark und beidseits um 20 Einheiten eingerückt. Das gilt auch für AnaChroma und Freeda. Feste Spalten bleiben unverändert.

### Reihenfolge bei Platzmangel

Zuerst Abstände reduzieren, dann Gruppen umbrechen oder die Vorschau anpassen. Erst danach darf der betroffene Bereich scrollen. Schrift und Klickflächen bleiben gut nutzbar. Gewöhnliche Formulare kommen ohne horizontales Scrollen aus.

Scrollleisten erhalten eine dunkle Spur und einen gut erkennbaren Griff mit Hover-Rückmeldung. Sie schließen bündig mit dem zugehörigen Feld ab. Listen, Modellkataloge, längere Texte, Chat, Protokolle, Spuren und Zoomansichten dürfen ihrem Inhalt entsprechend scrollen. Die Tastaturnavigation bringt das aktive Element in den sichtbaren Bereich.

## 4. Buttons und Farbzustände

Eckige Buttons behalten in allen Zuständen Größe und Textposition. Wechselt „Start“ zu „Abbrechen“, wechselt auch der Stil. Beim Verlassen endet der Hover.

| Funktion | In Ruhe | Beim Überfahren mit der Maus |
| --- | --- | --- |
| Normaler Button | Feld #181818, 1 px #333333, Text #F2F2F2. | Fläche #282828, Goldrahmen 2 px in #9C7C38. |
| Start und Anhängen | Feld #181818, 2 px #9C7C38, Schrift #C6A95E. | Fläche und Rahmen #C6A95E, Text #111111. „✓ Angehängt“ hält diese Rückmeldung kurz fest. |
| Laufenden Vorgang abbrechen | Roter Rahmen 2 px in #7F3939, helle Schrift. | Fläche und Rand #944545, Text #F2F2F2. Kein Goldrand. |
| Dialog schließen | „Abbrechen“ verwirft nur die Eingabe. Es bleibt ein normaler Dialogbutton. | Wie ein normaler Button mit goldenem 2-px-Rahmen. |

**Fokus.** Eine gestrichelte Linie von 1 px ersetzt den Rahmen. Sie ist hellgold (#C6A95E), bei roten Aktionen hellrot (#E58A8A). Hover hat am selben Button Vorrang. Beim Verlassen erscheint der noch bestehende Tastaturfokus nur bei aktiver Tastaturkennzeichnung wieder. Ein Mausklick allein erzeugt keine Fokuslinie.

**Gesperrt.** Fläche #181818, Rahmen 1 px #333333, Text #727272. Keine Hervorhebung oder Auslösung, auch wenn der Zeiger bereits über dem Button steht.

Grundfläche #111111, Bereiche #202020, Vorschau #000000, Haupttext #F2F2F2, Zusatztext #B8B8B8. Programmtitel und Tabellenköpfe hellgold, Abschnittstitel hell. Tasten, Eingabefelder und rechteckige Formulargruppen erhalten gerade Kanten. Für Checkboxen gilt die kleine Rundung in Abschnitt 5. Formen von Symbolen, Reglern, Vorschauen und nativen Systemelementen bleiben erhalten.

### Rückmeldung direkt am Auslöser

Wer eine Vorgabe mit einem einzelnen Befehl speichert oder übernimmt, soll den Erfolg dort sehen, wo die Aktion ausgelöst wurde. Das gilt, wenn die Änderung selbst nicht unmittelbar erkennbar ist. Bei einer Taste ersetzt eine kurze Bestätigung vorübergehend die Beschriftung. Bei einem geschlossenen Kontextmenü erscheint sie am betroffenen Element. In StereoFine zeigt die Taste „Als Ordnerausrichtung speichern“ kurz „Ordnerausrichtung gespeichert.“ an.

Die Bestätigung beginnt erst nach Erfolg. Bei rascher Wiederholung muss sie erneut erkennbar sein und die Anzeigedauer von vorn beginnen. Alte Timer dürfen keine neuere Meldung entfernen. Maße, Fokus und Bedienbarkeit bleiben erhalten. Bei einem Zielwechsel erlischt der Hinweis. Keine zusätzliche Dialogbestätigung, kein zusätzlicher Ton. Fehler und Abbrüche dürfen keine Erfolgsmeldung hinterlassen.

Automatisch gespeicherte Einstellungen, sichtbare Auswahländerungen und Aufträge mit eigener Fortschrittsanzeige behalten ihre bisherige Rückmeldung. In beiden Sprachen Einzelaktion, schnelle Wiederholung, Fehler, Zielwechsel und Rückkehr zur normalen Beschriftung prüfen.

### Abbruch und Leerlauf

„Abbrechen“ für einen Auftrag ist ausschließlich bei einem tatsächlich abbrechbaren Vorgang aktiv. Auch ein laufender Import oder Download kann diese Voraussetzung erfüllen. Ein Druck auf „Start“ allein reicht nicht aus. Während einer nicht mehr unterbrechbaren Phase und nach dem Ende entfallen Hover, Auslösung und Tabstopp. Die vorhandene Fachlogik entscheidet über den Zeitpunkt.

| Bedienform | Leerlauf | Abbrechbarer Vorgang |
| --- | --- | --- |
| AnaChroma, DepthTricia, Freeda, Scalerina, SplatTricia, TransCora und Wigglinde | Separate Abbruchtaste gesperrt | Taste freigegeben, sobald der Vorgang den Abbruch unterstützt |
| Dreamhild, RestoRenate und StereoFine | Gemeinsame Taste im Startzustand, ggf. gesperrt | Dieselbe Taste wechselt auf „Abbrechen“. Bei wartenden Aufträgen zeigt Dreamhild „Alles abbrechen“. |
| DiaDoris | Abbruchtaste ausgeblendet | Nur für die aktive Aufgabe einblenden |
| Eingabedialog | „Abbrechen“ links bleibt als neutrale Dialogaktion verfügbar | Verwirft nur die Eingabe im Dialog. Die bestätigende Aktion bleibt rechts. |

Beim Rollenwechsel unter dem Zeiger sofort neu zeichnen. Eine gehaltene Taste darf beim Wechsel keine zweite Aktion auslösen. Pause, vorgemerkter Stopp, Fortsetzen und Abbruch bleiben fachlich getrennt.

## 5. Felder, Auswahl, Listen und Schrift

Der Haken zeigt die gesetzte Auswahl, die hellere Zeile die Position des Mauszeigers. Goldene Spaltenüberschriften bleiben auch in Listen ohne Sortierfunktion erhalten.

| Element | Regel |
| --- | --- |
| Auswahlmenüs | Den aktiven Wert im geöffneten Menü mit einem goldenen Haken markieren. In gruppierten Menüs auch die zugehörige Kategorie kennzeichnen. Platz für den Haken reservieren. Hover allein ändert den Wert nicht. |
| Einzelauswahl | Genau ein Haken je gesetzter Auswahl. Nach Modellwechsel, Laden eines Presets oder Zurücksetzen sofort aktualisieren. Bei reinen Befehlen wie „Öffnen …“ und „Speichern …“ entfällt der Haken. |
| Mehrfachauswahl | Jede gewählte Option einzeln markieren. Kästchen und Beschriftung bilden zusammen die Klickfläche. Ein gesperrter gesetzter Wert bleibt mit grauer Fläche und hellem Haken sichtbar. |
| Listen und Tabellen | Nur anklickbare Köpfe erhalten Hover. Zwischen den Köpfen je eine Linie und darunter eine Abschlusslinie. Kein goldener Rahmen um die ganze Tabelle bei Mausklick. Zeilenauswahl und Tastaturziel bleiben unterscheidbar. |
| Eingaben | Editierbare Felder zeigen den Textcursor und eine feine goldene Fokuskante. Ausgegraute, gespeicherte Werte bleiben lesbar. Reine Pfadanzeigen ohne Bedienfunktion werden mit Tab übersprungen. |

### Kante einzeiliger Eingaben

Textfelder, Zahlenfelder und editierbare Kombifelder haben umlaufend eine einzelne sichtbare Linie von 1 px. In Ruhe und bei Sperre ist sie dunkelgrau (#333333). Bei Eingabefokus wechselt nur die Farbe zu Hellgold (#C6A95E). Bloßes Überfahren aktiviert die Kante nicht. Der Rahmen umfasst auch einen vorhandenen Pfeilbereich. Innenkante, Schrift, Textposition und Außenmaße bleiben beim Fokuswechsel stabil. Für die Pfeile gelten weiterhin die eigenen Hoverregeln. Die beiden vereinbarten Seed-Felder in Dreamhild und RestoRenate behalten als Ausnahme ihre einheitliche 2-px-Kante.

Bei 100, 125 und 150 Prozent alle vier Seiten der gezeichneten Felder prüfen. Dabei Hauptfenster und Dialoge berücksichtigen. Fokus per Klick und Tab, Überfahren, Sperren, Freigeben und Fokusverlust einbeziehen. Ein Vergleich der eingestellten Farben allein reicht nicht.

### Kästchen und verzweigte Listen

**Checkbox.** Zeichenfläche 24 × 24 mit 2 px Eckenradius und 2 px Randstärke. Leer mit Kante #757575 auf #202020, gesetzt mit Fläche #9C7C38 und hellem Haken. Hover über Kästchen oder Text hellt nur die Kante auf #C6A95E auf. Der Tastaturfokus erscheint als feine gestrichelte goldene Linie von 1 px, ohne Verrutschen oder zweiten Rahmen. Leertaste schaltet einmal. Bei einer Sperre die Auswahl lesbar in Grau erhalten. Beim erneuten Freigeben den bisherigen Wert anzeigen. Kompakte Modellkästchen getrennt prüfen.

**Radiobutton.** Bei 100 % misst der Kreis 22 px in einer Zeichenfläche von 24 × 24 px. Der Ring ist 2 px stark und leer grau #757575. Gewählt sind Ring und mittiger Punkt goldfarben #9C7C38. Zwischen Punkt und Ring bleibt die Grundfläche #202020 sichtbar. Hover über Kreis oder Text färbt allein den Ring hellgold #C6A95E. Bei Sperre bleibt die Auswahl in Grau ablesbar. Tab erreicht die aktive Wahl der Gruppe, die Pfeiltasten wechseln zwischen verfügbaren Einträgen. Reiter behalten ihre eigene Darstellung.

**Gemeinsame Zeichnung und Sichtprüfung.** Checkboxen und Radiobuttons verwenden dieselbe Zeichenroutine in allen Programmen. Die installierbaren Programme bleiben voneinander unabhängig. Die Ausgabe für leere, gewählte, gesperrte und überfahrene Felder sowie den Tastaturfokus bei 100, 125 und 150 Prozent am gezeichneten Steuerelement vergleichen. Dabei die tatsächlich sichtbare Fläche, den Rand, die Eckform, den Haken oder Punkt und die Ausrichtung zur Beschriftung prüfen. Nach Änderungen an gemeinsam verwendeten Elementen alle Vorkommen einschließlich Unterdialogen, beide Sprachen, Maus- und Tastaturbedienung sowie Rückkehr zum Auslöser prüfen. Eine reine Prüfung der Konfigurationswerte reicht dafür nicht.

**Auswahlfelder.** Geschlossene Felder erhalten eine einzelne feine Kontur. Bei editierbaren Kombifeldern umfasst die Eingabekante den Pfeilbereich. Der Pfeil ist auch bei Dateinamenzusätzen hellgold #C6A95E, bei gesperrten Feldern grau #727272. Das bestehende Hoververhalten bleibt erhalten. Bei der Verlagerung von Einstellungen in einen Dialog entfallen die bisherigen Bedienelemente für denselben Wert. Auch Kurzbefehle, Texte, gespeicherte Einstellungen und Tests prüfen.


**Einfache Auswahl.** Die hellere Zeile zeigt die Zeigerposition. Die gestrichelte Linie zeigt das Tastaturziel. Der feste goldene Haken zeigt die gespeicherte Wahl. Nur eine bestätigte Auswahl verschiebt den Haken. Escape behält den Wert und gibt den Fokus an den Auslöser zurück. Bei Mehrfachauswahl bleiben gesetzte Einträge unabhängig. Überschriften, Trennlinien und gesperrte Werte lösen nichts aus.

**Modell- und Voreinstellungsmenüs.** In den gruppierten Tk-Menüs von Dreamhild, RestoRenate und Scalerina und in den Voreinstellungen beider TransCora-Listen gilt für jede Ebene #181818 als Hintergrund, #282828 beim Überfahren und #F2F2F2 für den Text aktiver Einträge. Vorhandene goldene Gruppenüberschriften bleiben erhalten. „Laden“, „Speichern unter …“ und „Löschen“ sind Befehle. Sie erhalten keinen Auswahlhaken. Die Belegung von Tabellenzeilen bleibt davon unabhängig.

**Kontur geöffneter Menüs (Variante B).** Alle Programme verwenden bei selbst gestalteten Auswahl-, Modell-, Voreinstellungs- und Kontextmenüs sowie aufgeklappten Listen auf jeder Ebene eine einzelne, eckige Außenlinie von 1 px in #555555. Wo die Liste scrollt, umschließt die Kontur auch die Scrollleiste. Keine zusätzliche Linie um einzelne Einträge, kein zusätzlicher Schatten. Geschlossene Felder und die Tooltip-Kontur (#858585) bleiben unverändert. Bei nativ gezeichneten Menüs bestimmt das Betriebssystem die äußere Kante. Die Systemmenüs erhalten keinen zweiten Rahmen. Öffnen, erneutes Aufklappen, Verschachtelung, Tastatur, Auswahl und Schließen je Zielplattform prüfen.

**Verzweigtes Menü.** Kategorie und gewählter Eintrag zeigen denselben Auswahlpfad. Die Haken erhalten eine eigene Spalte, der Untermenüpfeil steht am gegenüberliegenden Rand. Öffnen per Hover bzw. Tastatur darf die Wahl nicht verändern. Bei eigener Menüführung öffnen Rechts oder Enter die nächste Ebene. Links oder Escape gehen eine Ebene zurück. Am rechten Rand nach links ausweichen. Jede Ebene muss vollständig erreichbar sein.

**Aufklappbare Liste.** Einrückung und Dreieck zeigen Ebene und Öffnungszustand. Beim Ein- oder Ausklappen bleibt die Auswahl erhalten. Ein ausgewähltes Kind bleibt über seinen Pfad erkennbar. Schalten und Auswählen bleiben getrennte Aktionen. Diese Vorgabe betrifft vorhandene Baumlisten und begründet keinen Austausch anderer Menüs.

**Tabellen.** Spaltenüberschriften bleiben hellgold (#C6A95E) auf dunklem Grund. Zwischen den Köpfen steht jeweils eine Linie, darunter eine Abschlusslinie. TransCora behält Sortierung und Mehrfachauswahl. Nur sortierbare Köpfe erhalten Hover. Dreamhild und Scalerina behalten die feste Reihenfolge. Ausgewählte Zeilen bleiben vollflächig hellgold (#C6A95E) mit dunkler Schrift (#111111), auch bei Mehrfachauswahl. Kein Akzentstreifen und kein goldener Rahmen um die ganze Tabelle. Die vier Tabellen verwenden 24 logische Pixel Zeilenhöhe. Vollständige Texte einschließlich langer Prompts bleiben abrufbar.

### Farben und Mausrad

**Grundsatz.** Bei einer reinen Farbanpassung bleiben Form, Position, Größe, Symbole, Klickflächen und Tastaturbedienung erhalten. Farben unterstützen die Erkennbarkeit im dunklen Programmfenster. Native Systemdialoge folgen dem Betriebssystem.

| Element | Vorgabe |
| --- | --- |
| Zahlenfeld mit Pfeilen | Pfeile hellgold #C6A95E auf #282828. Beim Überfahren wird nur die Fläche des betroffenen Pfeils heller (#404040). Gesperrte Pfeile sind grau #727272 auf #202020. Die vorhandenen Schritte und Grenzen bleiben erhalten. |
| Mausrad am Zahlenfeld | Nur das fokussierte, aktive Zahlenfeld ändert seinen Wert. Es verbraucht die Radbewegung auch am Grenzwert. Sonst kann der umgebende Bereich scrollen. Eine Radbewegung darf nie beides auslösen. Überfahren allein setzt keinen Fokus. |
| Auswahlpfeile | Bestehende Form und Position beibehalten. Aktiv hellgold #C6A95E, gesperrt grau #727272. Die Markierung der Auswahl und das Öffnen des Menüs bleiben unverändert. |
| Scrollleisten | Die vorhandene Spur bleibt dunkel. Richtwert #181818. Der Griff ist grau #555555 und wird beim Überfahren heller (#737373), beim Ziehen nach Möglichkeit #808080. Gesperrt #282828. Vorhandene Scrollleistenpfeile sind wie Zahlenfeld- und Auswahlpfeile hellgold #C6A95E, auch beim Überfahren und Drücken. Gesperrte Pfeile bleiben grau #727272. Keine zusätzlichen Pfeile, keine Änderung an Breite, Griffgeometrie oder Scrollweg. Beide Richtungen und Dialoge einbeziehen. |
| Symbolbuttons | Symbole, Beschriftungen, Hilfetexte und Aktionen bleiben erhalten. Für echte Buttons gelten die Zustände aus Abschnitt 4 einschließlich Tastaturfokus und Sperre. Statussymbole und Markierungen behalten ihre Bedeutung. |
| Schieberegler und Trennlinien | Darstellung und Verhalten vollständig beibehalten. Das gilt auch für vorhandene Zeigerwechsel, Hover, Griffe, Ziehen, Mausrad und Doppelklick. |

**Prüfung.** In Dreamhild und RestoRenate betrifft das Zahlenfeld „Varianten pro Bild“ (1 bis 100). Das Seed-Feld bleibt eine normale Eingabe. In DiaDoris auch die unterschiedlichen Schritte für Bildmaße und Zeitwerte prüfen. Mit und ohne Fokus, gesperrt sowie an beiden Grenzen testen. Pfeilklick und Pfeiltaste müssen weiterhin genau einen Schritt auslösen. Bei waagerechten und senkrechten Scrollleisten Pfeilfarbe und Griff getrennt in Ruhe, beim Überfahren, beim Drücken und bei Sperre prüfen. Leisten ohne Pfeile behalten ihr Aussehen. Fenstermaße, Startpositionen und geschützte Bedienelemente vor und nach der Anpassung am Windows-Paket auf Deutsch und Englisch bei 100, 125 und 150 % abgleichen.

### Gemeinsame Maße bei 100 %

Die Höhe richtet sich nach der Zeile, die Breite nach dem Inhalt. Das Außenmaß schließt beide Rahmenkanten ein. Alle Maße sind logische Pixel bei 100 %. Genau einmal skalieren. Die folgenden Werte für 125 und 150 % sind Orientierung für das gerenderte Ergebnis. Halbe Pixel passend zum System runden.

| Funktion | 100 % | 125 % | 150 % | Anwendung |
| --- | ---: | ---: | ---: | --- |
| Kompakte Zeile | 24 | 30 | 36 | Eingabe, Auswahl und Zahlenfeld in TransCora und Scalerina, sofern Text und beide Pfeile passen |
| Reguläre Zeile | 28 | 35 | 42 | Einzeilige Eingabe, Auswahl, Zahlenfeld, kleine Aktion und F1 |
| Checkbox | 24 | 30 | 36 | Quadratische Zeichenfläche, reguläre Zeile mindestens 28 px hoch, Text mit anklickbar |
| Kopf und Werkzeuge | 32 | 40 | 48 | Gemeinsame Ober- und Unterkante. Stimmige vorhandene 30 bis 33 px dürfen bleiben. |
| Große Hauptaktion | 42 | ca. 53 | 63 | Bestehende große Leisten wie bei DepthTricia und SplatTricia |
| Zwei Textzeilen | 46 | ca. 58 | 69 | Referenz für AnaChromas Verfahrenswahl. Beide Zeilen einschließlich Unterlängen müssen passen. |
| Tabellenzeilen | 24 | 30 | 36 | TransCora, Dreamhild und Scalerina. Kopf und Symbole dürfen höher sein. |
| Andere Listen | 24 oder 28 | 30 oder 35 | 36 oder 42 | Kompakte oder reguläre Zeile. |

**Höhenregel.** Zuerst die wirkliche Zeilenhöhe der Schrift einschließlich Unterlängen messen. Innenabstände, beide Rahmen, Pfeile, Haken und gegebenenfalls größere Systemsymbole berücksichtigen. Das größte benötigte Außenmaß einer Zeile gilt für die ganze Zeile. Bei 29 px nativem Mindestbedarf die Zeile auf 29 px anheben. Änderungen von Fokus und Hover verschieben keine Nachbarn. Mehrzeilige Felder nach der Zahl vollständig sichtbarer Zeilen auslegen. Beim Vergrößern erhalten Vorschau und freie Textbereiche den Zusatzplatz. Schriften nicht zur Platzgewinnung verkleinern.

**Breitenregel.** Für jede Gruppe vor dem Einblenden die längsten deutschen und englischen Werte, Zustandswechsel und Zeichenfolgen messen. Die größte auf 100 % zurückgerechnete Breite aus 100, 125 und 150 % verwenden. Bei einfachen Eingaben zunächst 16 px und bei Auswahlfeldern etwa 34 px für Innenabstände, Rahmen und Pfeil einplanen. Den tatsächlichen Platz am Widget nachmessen, dann auf eine passende Stufe aufrunden. Menübreite separat mit Haken, Untermenüpfeil und längstem Eintrag bestimmen. Gleichartige Felder in einer Gruppe erhalten dieselbe Breite. Abstände folgen 4, 8, 12 und 16 px.

| Rolle | Richtwert Breite | Bedingung |
| --- | ---: | --- |
| Varianten pro Bild | 64 | 1 bis 100 und zwei Pfeile |
| Bildrate | 80 | Einschließlich Nachkommastellen, z. B. 23,976 |
| Sprachwahl | 96 | Grundmaß 96 × 28. In der Kopfzeile gilt die gemeinsame Zeilenhöhe. |
| Bildgröße | 112 | 3840 × 2160 |
| Bildgröße mit Verhältnis | 152 | 1536 × 640 (2.40:1) |
| Seed | 168 | Bis zu 20 Ziffern, sofern unterstützt. Separate Tasten zusätzlich einplanen. |
| Modell oder Gerät | ab 160 | Nach längstem mitgelieferten Namen erweitern. Freie Namen vollständig zugänglich machen. |
| Gleichrangige Aktionstasten | ab 136 | Für die längeren Zustände wie „Auftrag anhängen“, „✓ Angehängt“ und „Alles abbrechen“. Kompakte bestehende Leisten getrennt prüfen. |
| Pfad und Dateiname | flexibel | Verfügbaren Platz nutzen, Dateiname und Endung lesbar halten. Volltext über bestehende Anzeige oder Hinweis zugänglich machen. |

**Messbeispiel.** Bei 13 px Segoe UI benötigt „Deutsch“ 46 px, „English“ 41 px. Ein gemessenes CTk-Feld von 96 px bietet 62 px Textfläche, somit 16 px Reserve. Bei 125 und 150 % betrugen die Reserven 21 und 22 px. In ttk ergab die identische Angabe `width=10` je nach Schrift und Thema Außenbreiten von 81 und 97 px. Deshalb Außenmaße auf dem Zielsystem prüfen. Beim Umschalten zwischen den Sprachen bleibt die Breite stabil.

**Platzbedarf.** Zehn Zeilen von 21 auf 28 px zu erhöhen beansprucht 70 px zusätzliche Höhe. In dichten Formularen zuerst Abstände und Aufteilung prüfen. Der letzte Befehl, die Statusreserve von StereoFine und der Bildausschnitt bleiben erhalten. Die reguläre Anordnung ist der Ausgangspunkt. Für schmale Spalten kann die Beschriftung oberhalb des Felds stehen, sofern die zusätzliche Höhe vertretbar ist.

### Tooltips

**Darstellung.** Neutrale, kurze Erläuterung in 12 px, Schrift #F2F2F2, Hintergrund #303030. Umlaufender durchgezogener Rahmen 1 px in #858585, seitlich 10 px und vertikal 7 px Innenabstand. Der Rahmen hebt sich von der Innenfläche mit 3,58 zu 1 und von #202020 mit 4,42 zu 1 ab. Gold bleibt für Bedienzustände reserviert. Kurze Hinweise einzeilig, längere ab etwa 340 px Textbreite umbrechen. Absätze bewahren und die Breite bei knapper Arbeitsfläche weiter begrenzen.

**Verhalten.** Normale Erklärungen nach 500 ms Aufenthalt über demselben Ziel oder nach Tastaturfokus anzeigen. Ausstehende Timer beim Zielwechsel verwerfen. Ein Hinweis übernimmt weder Fokus noch Aktivierung. Klick auf den Auslöser, Escape, Wechsel des Ziels oder Fensters, Ausblenden und Zerstören des Felds schließen ihn. Escape schließt zuerst den Hinweis und darf dabei weder den Dialog noch den Auftrag abbrechen. Beim Wechsel in den Hinweis die Lücke kurz überbrücken. Den Text lesbar lassen, solange er betrachtet wird.

**Position.** 6 px unter dem Feld, bei Platzmangel darüber. Seitlich innerhalb der nutzbaren Arbeitsfläche des aktuellen Monitors ausrichten. Taskleiste, negative Monitorpositionen und Skalierung berücksichtigen. Eingabe und Zeiger bleiben frei. Nach Fensterwechsel keine verwaisten Hinweise.

**Sonderfälle.** Vollständige Prompts in Dreamhild bleiben der richtigen Zeile zugeordnet und scrollbar. Die direkte Volltextanzeige bei Fortschrittsmeldungen einschließlich Kopieren und Escape bleibt erhalten. Wichtige Informationen bleiben dauerhaft sichtbar. Bereits verständliche Felder benötigen keinen zusätzlichen Hinweis. Für die eigenen Hinweise gilt die neutrale Sprache aus Abschnitt 6. Die Prompt-Assistenz behält ihre eigene Ansprache.

### Schriftgrößen und Ausnahmen

**Zwei Größenklassen.** Die reguläre Klasse gilt für die meisten Oberflächen. TransCora und Scalerina verwenden die kompakte Klasse für ihre dichten Formulare, Listen und Aktionszeilen. Weitere Ausnahmen stehen unten. Die Klasse richtet sich nach der Aufgabe. Die kompakte Grundschrift gilt hier für die Bedienelemente der Hauptfenster einschließlich der zugehörigen Listen und Menütexte. Beim Verkleinern des Fensters oder beim Wechsel des Modells bleibt sie gleich.

**Schriftfamilie.** Unter Windows gilt Segoe UI für den Text der Anwendung. Unter macOS und Linux wird die jeweilige Systemschrift mit vergleichbarer Lesbarkeit verwendet. Die Schrift für normale Buttons, Eingaben, Checkboxen, Menüfelder und deren geöffnete Listen ausdrücklich abgleichen. Auch bei identischer Größenangabe kann die vom Steuerelement geerbte Schrift abweichen. Die Schrift der nativen Fensterleiste und der Betriebssystemdialoge bestimmt das System.

**Einheiten.** Die Tabelle nennt logische Pixel bei 100 % Skalierung. Die Angaben bezeichnen die eingestellte Schriftgröße. Die sichtbaren Buchstaben sind je nach Schrift unterschiedlich hoch. Bei 96 dpi entsprechen 9 pt rechnerisch 12 px und 10 pt rund 13,3 px. Die vorhandenen 10 pt in Tk/ttk und 13 px in CustomTkinter gelten als gleichwertig, wenn der Vergleich der gerenderten Texte das bestätigt. Skalierung genau einmal anwenden. Größere Systemschrift und Bedienhilfen berücksichtigen.

| Verwendung | Regulär | Kompakt |
| --- | --- | --- |
| Programmname im Fenster | 26 px fett | 26 px fett |
| Untertitel zum Programmnamen, sofern vorhanden | 14 px | 14 px |
| Abschnittsüberschrift | 15–16 px fett | 13 px fett |
| Unterüberschrift, kurze Gruppenbezeichnung | 13 px fett | 13 px fett |
| Normaler Button, Checkbox, Eingabe, Auswahlfeld und Menütext | 13 px | 12 px |
| Listen und Tabellen | 13 px | 12 px |
| F1-Schaltfläche und Text der Bedienhilfe | 13 px | 13 px |
| Hinweise, ergänzende Erklärungen und Tooltips | 12 px | 12 px |
| Status und Messwerte | 12–13 px je Funktion | 12–13 px je Funktion |

Ohne Zusatz gilt normale Schriftstärke. Die Farben aus Abschnitt 4 bleiben maßgeblich. Goldene Spaltenüberschriften behalten ihre Hervorhebung. Sie werden nicht allein wegen ihrer Farbe zusätzlich fett gesetzt. Für dieselbe Funktion gilt dasselbe Maß. Wo die Tabelle einen Bereich nennt, muss sich der Unterschied aus der Gliederung oder dem Platzbedarf ergeben. Die Wahl zwischen 12 und 13 px für Statusangaben folgt der Funktion. Hauptwerte nutzen in der Regel 13 px, Zusatzinformationen 12 px. Als Richtwert für reguläre Abschnittsüberschriften gelten 16 px fett.

**Aktionen und Dialoge.** Große Startbuttons in 42 px hohen Aktionsleisten verwenden 15 px fett. Bei kleineren Aktionszeilen gilt die jeweilige Grundschrift, sofern unten keine Ausnahme benannt ist. Wechselt derselbe Button zwischen Start und Abbruch, bleiben Schriftmaß und Platzbedarf konstant. Ein separater Abbruchbutton behält die normale Grundschrift. Gemeinsame Bestätigungsdialoge verwenden 13 px für Text und Buttons. Die F1-Schaltfläche bleibt in beiden Klassen bei 13 px normal mit dem Mindestmaß aus Abschnitt 6. Programme ohne Bedienhilfe erhalten dadurch keinen zusätzlichen Button. Die Hilfe behält ihre abgestuften Überschriften und hervorgehobenen Kürzel.

**Sonderzeichen und Inhalte.** Eigene Symbolschriften für Pfeile, Haken, Sterne, Ampel oder Infozeichen bleiben zulässig. Für technisch ausgerichtete Protokolle ist eine Festbreitenschrift sinnvoll. Die Vorgaben betreffen die Oberfläche. Schriften in Bildern, Videos, gestalteten Rahmen, Titeln und gespeicherten Projekten werden durch diese Regeln nicht verändert.

#### Programmtitel und Untertitel

**Breite Kopfzeilen.** Der Programmname steht links in Hellgold (#c6a95e), 26 px fett. Die Beschreibung folgt unmittelbar rechts mit 12 logischen Pixeln Abstand, in Grau (#b8b8b8), 14 px normal. Die Schriftgrundlinien optisch aufeinander abstimmen. Freier Platz folgt hinter der Beschreibung. Bis zu den nächsten Bedienelementen mindestens 12 logische Pixel frei halten.

**Seitenleisten.** Bei StereoFine, AnaChroma und Freeda steht der Untertitel linksbündig unter dem Namen und nutzt auch den Platz unter der Sprachwahl. Beide Trennlinien, Statusbereich und nutzbare Höhe der Seitenleiste bleiben unverändert.

**Platzbedarf.** Vor dem Einblenden die längsten deutschen und englischen Texte mit der tatsächlichen Schrift messen und die Steuerelemente in voller Breite einplanen. Bei gleicher Fensterbreite bleiben Position und Höhe beim Sprach-, Geräte-, Preset-, Reiter- und Projektwechsel stabil. Bei zu wenig Breite die Beschreibung unter den Namen setzen, beim Vergrößern wieder daneben. Schriftgrößen und Bedienflächen erhalten. Keine abgeschnittenen Texte, nachträglichen Sprünge oder Leerzeilen. Für DepthTricia und DiaDoris gelten die folgenden Sonderfälle.

**Versionsangabe · Ergänzung vom 29. Dezember 2026 für alle elf Programme.** Im Hauptfenster steht die Programmversion genau einmal in der Systemtitelleiste. Das gemeinsame Muster lautet „Programmname – Version“, beispielsweise „Wigglinde – 1.2“. Den Wert aus der Programmversion beziehen. Die goldene Überschrift zeigt nur den Namen. Neben der Sprachwahl und im Untertitel entfällt die Versionsangabe. Bei DiaDoris folgen Projektname und gegebenenfalls Änderungsstern weiterhin hinter der Versionsangabe. Eigene Info-Dialoge bleiben davon unberührt.

Beim Start und nach Sprachwechsel, Reiterwechsel oder Projektwechsel den Titel mit der aktuellen Programmversion vergleichen. Die Versionsangabe bleibt dabei unverändert. Im Hauptfenster darf keine zweite, separat gepflegte Versionsnummer erscheinen.

| Programm | Deutsch | Englisch | Anordnung und Prüffall |
| --- | --- | --- | --- |
| Dreamhild | Bildgenerierung | Image generation | Rechts neben dem Namen. Alle drei Menüs einschließlich langer Geräteanzeige mit Neustartzeichen und die höchste Einstellungsansicht prüfen. |
| RestoRenate | Bildrestaurierung und -bearbeitung | Image Restoration and Editing | Wie Dreamhild. Bei schmalem Fenster auch das Zurückwechseln in eine Zeile prüfen. |
| SplatTricia | 3D-Punktwolken zu Stereo-3D | 3D point clouds to stereo 3D | Neben dem Namen. Die Sprachwahl bleibt rechts. |
| DepthTricia | 2D-Fotos zu Stereo-3D mit Tiefenkarten | 2D photos to stereo 3D using depth maps | Neben dem Namen. Preset-Bezeichnung, Auswahl und Modellinfo bilden eine Gruppe. Wenn die Breite nicht reicht, steht nur die Modellinfo unter der Auswahl. Die Info selbst bleibt einzeilig. |
| TransCora | 3D-Videos und Stereofotos konvertieren | Convert 3D videos and stereo photos | Neben dem Namen. Beide Reiter zeigen denselben Text auf gleicher Höhe. Tonoptionen prüfen. |
| Wigglinde | Wiggle-Animationen aus Stereofotos | Wiggle animations from stereo photos | Zwischen Name und Sprachwahl, ohne zusätzliche Zeile. |
| Scalerina | Videos hochskalieren | Upscale videos | Zwischen Name und Sprachwahl, ohne zusätzliche Zeile. Zeitachse und Ergebnisliste behalten ihren Platz. |
| DiaDoris | Stereoschauen gestalten | Create stereo slide shows | Neben dem Namen. Anzahl, Dauer und Format stehen zusammen vor der Sprachwahl. Bei Platzmangel hat die Projektinformation Vorrang vor der optionalen Beschreibung. |
| StereoFine, AnaChroma und Freeda | Bestehende Texte | Bestehende Texte | Unter dem Namen in der Seitenleiste. |

**Prüfung vor der Übernahme.** Unter Windows bei Full HD mit 100, 125 und 150 % jeweils Deutsch und Englisch im Startfenster und bei Mindestgröße vergleichen. Vor dem ersten Anzeigen die tatsächlichen Textbreiten, Menübreiten und Zeilenhöhen ermitteln. Bei gleicher Fenstergröße darf der Kopf beim Wechsel von Sprache, Reiter, Modell oder Projekt nicht springen. Dafür innerhalb derselben Fenstergröße die längste benötigte Beschriftung einplanen. Den Wechsel der Anordnung beim Verkleinern und Vergrößern an der gemessenen Breite prüfen.

Für jede Ausnahme im Prüfbericht Fenstermaß, Skalierung, Sprache und den konkreten Platzgewinn festhalten, etwa die zusätzlich sichtbare Einstellungszeile. Passen vollständige Texte und geschützte Bedienelemente auch dann nicht zusammen in den verfügbaren Raum, bleibt die Umstellung bis zur Klärung offen. Die bisherigen Aufnahmen belegen die Ausgangslage. Der Platzbedarf der neuen Anordnung muss an den fertigen Programmen geprüft werden.

#### Geschützter Statusbereich von StereoFine

Die bestehende Aufteilung bleibt erhalten. Der Status darf den verfügbaren Platz zwischen den festen Linien der scrollbaren Seitenleiste nicht verringern. Die folgenden Maße beziehen sich auf die bisherige Darstellung bei 100 %.

| Inhalt | Schrift | Reservierter Platz |
| --- | --- | --- |
| Eingabe und Dateiname | 13 px | 38 px für bis zu zwei Zeilen |
| Analyseverfahren und Modell | 13 px | 38 px für beide Zeilen zusammen |
| Vertikaler Fehler, Verschiebung, Rotation und Vergenz | 13 px | je 19 px |
| Deviation mit Ampel | 13 px | 19 px |
| Nah- und Fernpunkt oder laufende Berechnung | 13 px, während der Berechnung fett und hellgold | gemeinsam 19 px |
| Warnung oder Speicherfehler | 12 px fett und hellgold | 36 px für bis zu zwei Zeilen, auch im leeren Zustand |
| Scheinfensterüberschrift und Werte | 13 px fett bzw. 12 px normal | je 19 px |
| Einstellungsstatus in der Fußzeile | 12 px | bestehende Zeile neben dem Favoritenstern |

Zeilenhöhen, Zwischenräume, Symbolplätze und Umbruchregeln bleiben zusammen erhalten. Auch der Favoritenfilter in der F1-Zeile behält seine 12 px in Fettschrift. Die Werte rechtsbündig an der tatsächlichen Schriftbreite ausrichten. Bei langen Vergenzwerten zuerst den optionalen Klammerzusatz der Bezeichnung kürzen. Zahlen und Einheiten bleiben vollständig. Für lange Dateinamen bleibt die bestehende zweizeilige Darstellung mit Auslassungszeichen zulässig. Diese Ausnahme gilt nicht für mitgelieferte Menüeinträge.

Im Referenzfenster belegt der Statusrahmen bei 100 % einschließlich Zwischenräumen 276 logische Pixel. In der Windows-Testreihe zur Fassung 0.5 blieben im Full-HD-Startfenster zwischen den festen Linien **270 / 232 / 102 physische Pixel** bei 100 / 125 / 150 %. Das sind Vergleichsmessungen für dieselbe Umgebung. Den Bereich nicht auf diese Höhen festsetzen. Bei gleichem Aufbau darf durch die Schriftumstellung kein Platz verloren gehen. Bei abweichenden Systemschriften gilt zusätzlich die vollständige Bedienzeile aus Abschnitt 3.

#### Auswirkungen auf die elf Programme

Für die Kopfzeilen gilt die [aktuelle Regel](#programmtitel-und-untertitel). Die folgende historische Übersicht vergleicht die Entwicklungsstände zur Fassung 0.5 mit den Vorgaben für eine spätere Übernahme. Sie dokumentiert keine bereits ausgeführte Umstellung. Bei geerbten Schriften zuerst die tatsächlich verwendete Familie, Stärke und Größe prüfen. Entspricht die Darstellung dem Ziel, bleibt sie erhalten.

| Programm | Was sich bei einer Übernahme ändern würde | Was erhalten bleibt |
| --- | --- | --- |
| StereoFine 1.6 | Nur abweichende Schriften außerhalb des geschützten Statusbereichs abgleichen. Für das Hauptfenster ist keine Größenänderung vorgesehen. | Titel 26, Abschnitte 16, Bedienelemente und F1 13, große Startaktion 15 fett. Status und Platz zum Scrollen wie oben. |
| AnaChroma 1.2 | Die geerbte Schrift der normalen Buttons einschließlich F1 und der Menüs mit Segoe UI 13 abgleichen. | Titel 26, Abschnitte 16. „Bild speichern“ bleibt bei 14 fett in der 38 px hohen Zeile. Die Vorschau und die beiden festen Linien bleiben an ihrem Platz. |
| Freeda 1.4 | Normale Buttons, F1 und Auswahlfelder mit Segoe UI 13 abgleichen. | Titel 26, abgestufte Abschnittstitel 15 und 16, Hinweise 12. Schriften für Bildrahmen und Bildbeschriftung bleiben frei wählbar. |
| DepthTricia 1.1 | Bei geerbten Schriften besonders Menüs, Checkboxen und den getrennten Abbruchbutton auf 13 normal abgleichen. | Titel 26, Abschnitte 16, Status 13, Start 15 fett. Die drei Spalten und die einzeilige Preset-Information bleiben erhalten. |
| SplatTricia 1.2 | Wie bei DepthTricia die normalen Bedienelemente und die Menüs auf 13 normal abgleichen. | Titel 26, Abschnitte 16, Status 13, Start 15 fett. Auch lange Statusmeldungen lassen beide Aktionen stehen. |
| Wigglinde 1.2 | Titel von 25 auf 26 px fett vereinheitlichen. Doppelte Versionsangabe entfernen. Geerbte Button- und Menüschriften an die vorhandenen Beschriftungen mit 13 px anpassen. Lange Gerätenamen geöffnet und geschlossen messen. | Die kompakten Zeilen bleiben in ihrer bisherigen Aufteilung. |
| RestoRenate 1.8 | Titel von 18 pt (rund 24 px) auf 26 px fett bringen. Beschreibung und Platzierung wie oben prüfen. Abweichende Tk-Vorgaben für Feldtexte und Menüs an die vorhandenen 10 pt angleichen. | Grundschrift, Prompttext und F1 10 pt. Kurze Gruppenüberschriften bleiben bei 10 pt fett. Die Aktionen bleiben sichtbar. |
| Dreamhild 1.3 | Titel und Beschreibung wie bei RestoRenate behandeln. Geerbte Beschriftungen, Menüs und Text der Warteschlange gegen 10 pt prüfen und bei Abweichung angleichen. | Kurze Gruppenüberschriften 10 pt fett. Start und „Auftrag anhängen“ bleiben gleich groß. Promptfunktionen und Infozeichen bleiben erhalten. |
| TransCora 1.3 | Beschreibung zum Namen rücken und bisherigen Titel (15 pt normal) mit dem regulären Maß vergleichen. Formular- und Listenfelder auf 9 pt abstimmen. Die bisher separat auf 13 px gesetzten Checkboxtexte im kompakten Formular an 12 px angleichen. | Sortierbare goldene Spaltenköpfe, Mehrfachauswahl und Platz für die Tonoptionen. |
| Scalerina 1.2 | Bisherigen Titel (15 pt normal) wie bei TransCora prüfen. Kompakte Formulartexte und Checkboxen wie bei TransCora auf 9 pt bzw. 12 px abstimmen. | Zweizeilige Statusreserve, Ergebnisliste mit goldenen Überschriften und Zeitachse. |
| DiaDoris 0.2 | F1 und normale Bedienelemente vom geerbten Tk-Schriftbild auf Segoe UI 10 pt umstellen. Den Programmnamen von 18 pt auf 26 logische Pixel fett in Segoe UI bringen. | Für dichte Spurbeschriftungen und Zeitangaben sind 12 px zulässig. Wiedergabe, Export und vier Spuren bleiben erreichbar. Die Schriftwahl im Titeleditor betrifft weiterhin die Ausgabe. |

#### Prüfung vor einer Schriftumstellung

1. Vorher und nachher dieselbe Ansicht in Deutsch und Englisch bei Full HD mit 100, 125 und 150 % vergleichen. Schriftfamilie, Größe, Stärke, Zeilenhöhe und Position je betroffener Gruppe erfassen. Bei F1 auch den Text innerhalb des Rahmens vergleichen.
2. Lange Menüeinträge geöffnet und geschlossen mit Haken, Pfeil und Innenabständen prüfen. Bei Platzbedarf zunächst die Breite innerhalb der bestehenden Gruppe prüfen. Keine einzelne Beschriftung zur Platzersparnis verkleinern. Bei einem Konflikt mit einer geschützten Aufteilung die Änderung bis zur Klärung zurückstellen.
3. In StereoFine Normalzustand, Warnung, Berechnung, Speicherfehler, lange Dateinamen, ältere Vergenzwerte und große Deviation prüfen. Statusrahmen, Fußbereich, Start, Speichern und F1 müssen beim Wechsel an derselben Stelle bleiben. Beide Trennlinien und der nutzbare Scrollbereich werden mit der bisherigen Fassung verglichen. Zusätzlich den vorhandenen Status-Test bei 200 % ausführen.
4. Die jeweilige Ausnahme aus der Programmtabelle mitprüfen. Die Prüfung am fertigen Windows-Paket ergänzen, sobald die Schriftänderung umgesetzt ist. Ein Quelltest mit Ersatzschrift kann die tatsächliche Darstellung unter Windows nur teilweise abbilden.

## 6. Bedienung und Verarbeitung

### F1-Hilfe

Eine vorhandene F1-Hilfe erhält einen neutralen, eckigen Button „F1 · Bedienhilfe“ bzw. „F1 · Controls“ am bisherigen Zugang. Als gemeinsames Mindestmaß gelten 112 × 28 logische Pixel. Bei größerer Systemschrift wächst der Button so weit, dass die Beschriftung vollständig sichtbar bleibt. Maßgeblich sind die Zustände des normalen Buttons aus Abschnitt 4, einschließlich des einzelnen gestrichelten Fokusrahmens und des goldenen Hover-Rahmens. Bei Platzmangel in der Fußleiste dürfen Nachbarelemente in eine eigene Zeile wechseln.

Klick, Leertaste, Enter und Ziffernblock-Enter am fokussierten Button sowie F1 öffnen dieselbe vorhandene Hilfe. Wiederholtes Öffnen darf keine doppelten Fenster erzeugen. Escape schließt die Hilfe und gibt den Fokus an das aufrufende Fenster zurück. Hilfetexte und anwendungsspezifische Kürzel bleiben erhalten.

Das betrifft StereoFine, AnaChroma, Freeda, RestoRenate, Dreamhild und DiaDoris. Ohne vorhandene F1-Hilfe entfällt der Button. Sobald eine hinzukommt, gilt dieselbe Regel.

### Sichtbarer Tastaturfokus

Diese Regel gilt für alle programmeigenen Hauptfenster, Dialoge, Menüs und Listen. Der tatsächliche Eingabefokus und seine sichtbare Kennzeichnung sind getrennt. Die Art der Bedienung entscheidet, wann der gestrichelte Fokusrahmen gezeigt wird.

- **Beginn.** Erst Tab oder Umschalt+Tab schaltet die sichtbare Kennzeichnung ein. Beim Programmstart, beim Öffnen mit der Maus, bei automatischer Fokusvergabe und beim Wiederherstellen eines Fensters entsteht kein gestrichelter Rahmen. Ein Fokusereignis allein aktiviert die Kennzeichnung nie.
- **Navigation.** Nach der Aktivierung folgt die Kennzeichnung dem Tastaturziel, auch bei der Navigation mit Pfeiltasten innerhalb einer Gruppe, Liste oder eines Menüs. Nur das aktive Ziel wird gekennzeichnet. Die vorhandenen Kurzbefehle und die fachliche Funktion der Pfeiltasten bleiben erhalten.
- **Maus.** Ein Mausklick beendet die sichtbare Kennzeichnung auch beim Klick auf das bisherige Tastaturziel oder ins Leere. Bloßes Bewegen der Maus beendet sie nicht. Die bestehenden Hoverregeln gelten weiter. Nach dem Verlassen eines Buttons darf die gestrichelte Linie nur zurückkehren, wenn die Tastaturkennzeichnung noch aktiv ist.
- **Eingabe.** Nach einem Klick in ein editierbares Feld bleibt die Schreibmarke sichtbar. Text eingeben, löschen oder markieren aktiviert keinen gestrichelten Rahmen. Die feine Eingabekante, ein Auswahlhaken und eine markierte Zeile erfüllen jeweils eine eigene Aufgabe. Es darf kein zweiter Rahmen hinzukommen.
- **Menüs und Dialoge.** Bei aktiver Tastaturnavigation geht die Kennzeichnung beim Öffnen mit der Tastatur auf das Ziel im Menü oder Dialog über. Nach der Rückkehr mit Escape ist der Auslöser wieder erkennbar, sofern er verfügbar ist. Nach reiner Mausbedienung erzeugt Escape allein keine Kennzeichnung. Ein späterer Mausklick im Menü oder Dialog beendet sie auch für die Rückkehr. Tab im geöffneten Dialog aktiviert sie wie im Hauptfenster.
- **Prüfung.** Im fertigen Programm Start und Wiederherstellung, Mausklick, Zeigerbewegung, Schreiben, Tab in beiden Richtungen, Pfeiltasten, Sperren, Öffnen und Schließen mit der Maus und mit der Tastatur vergleichen. Den Wechsel zwischen beiden Bedienarten am selben Element einschließen. Den sichtbaren Rahmen und das tatsächliche Eingabeziel getrennt prüfen. Der Wechsel darf die Geometrie nicht verändern.

Eine Aktion wird durch Maus oder Tastatur genau einmal ausgelöst. Wer den Fokus wechselt, kann vor dem nächsten Tastendruck erkennen, welches Element die Eingabe erhält.

| Situation | Verhalten |
| --- | --- |
| Tab und Umschalt + Tab | In sichtbarer Arbeitsreihenfolge vorwärts und rückwärts navigieren. Gesperrte und ausgeblendete Elemente überspringen. Ein aktives Feld bei Bedarf ins Sichtfeld scrollen. Plattformübliche Tastaturnavigation beachten. |
| Leertaste und Enter | Leertaste, Enter und Nummernblock-Enter lösen den fokussierten Aktionsbutton genau einmal aus. Leertaste schaltet Checkboxen. Lokale Eingaben haben Vorrang vor globalen Kürzeln für Start, Speichern oder Wiedergabe. |
| Text und Eingabefokus | Tab wechselt in Prompt- und Anfragefeldern zum nächsten Bedienelement. Fachliche Texteditoren mit benötigten Tabulatoren dürfen abweichen. Ein Klick ins Leere beendet den Eingabefokus, ohne Text oder Werte zu löschen. |
| Dialoge | „Abbrechen“ links, bestätigende Aktion rechts. Helle Schrift, goldener Hover-Rahmen. Escape schließt das vorderste Menü oder bricht den Dialog ab. Danach Fokus zurück zum Auslöser, sofern er verfügbar ist. |
| Regler und Mausrad | Dunkle Spur, goldener Fortschritt, hellgoldener Griff. Gesperrte Regler grau. Bei vorzeichenbehafteten Werten Nullpunkt zeigen. Ein Radschritt verändert nur ein Ziel. Zeitachsen behalten ihre eigenen Schrittweiten. |
| Sprache und Hilfe | Deutsch und Englisch vollständig prüfen. Neutrale Tooltips und Hilfetexte. Kurze Hinweise bei Bedarf, nach 500 ms gemäß Abschnitt 5. Nur erklärungsbedürftige Bedienung und vorhandene Kürzel in der F1-Hilfe erläutern. Die Prompt-Assistenz darf persönlich antworten. |

**Menüs.** Pfeiltasten bewegen die Auswahl, Enter bestätigt, Escape schließt. Die vorgesehene Tastatursteuerung für Bildjustage, Texte und Zeitleisten bleibt im jeweiligen Arbeitsbereich erhalten.

**Sprache und Benennung.** Eigennamen, Dateipfade und eigene Presets bleiben beim Sprachwechsel unverändert. „…“ kennzeichnet eine folgende Auswahl oder Eingabe. In der Stereoansicht heißen die Bilder „linkes Halbbild“ und „rechtes Halbbild“, auf Englisch „left view“ und „right view“.

| Verwendung | Deutsch | Englisch |
|---|---|---|
| Stereopaar | linkes Halbbild, rechtes Halbbild, beide Halbbilder | left view, right view, both views |
| Größenänderung | Skalieren | Resize |
| Vorbereitung | Skalierung wird vorbereitet | Preparing to resize |
| Bearbeitung | Bild wird skaliert, Bild wird mit {Modell} skaliert | Resizing image, Resizing image with {model} |
| Abschluss | Skalierung wird abgeschlossen | Finishing resize |
| Fortschritt | Schritt 2 von 8, Kachel 2 von 8 | step 2 of 8, tile 2 of 8 |
| Bildinformationen | 1 Schritt, 2 Schritte | 1 step, 2 steps |

„Auge“ bezeichnet ein Sehorgan. Bei Zeilensprungvideo haben Halbbilder eine andere Bedeutung als bei Stereoaufnahmen. Größenänderungen dürfen im erläuternden Text als Vergrößern oder Verkleinern bezeichnet werden, wenn die Richtung feststeht. Modellnamen und die Bezeichnung „Upscaler“ bleiben erhalten.

**Bildgenerierungsmodelle in Dreamhild.** Letzte Auswahl, Modellvorgaben, mitgelieferte und eigene Generierungspresets speichern im Feld `model` ausschließlich den festen Katalogschlüssel. Der Schlüssel bleibt bei einem kompatiblen Versionswechsel erhalten. Beispielsweise verweist das mitgelieferte Preset StereoFine auf `illsemi`. Der Anzeigename wird dem aktuellen Katalog entnommen. Keine Erkennung alter Anzeigenamen, Versionsaliase oder stillschweigende Umschreibung von Preset-Dateien. Die tatsächliche Modelldatei bleibt für die Wiedererkennung von Bildinformationen maßgeblich. Bei Modellupdates auch die mitgelieferten Presets mit dem neuen Checkpoint prüfen. Die Regel bezieht sich auf die Bildgenerierung. Skalierer, Sprachmodelle und Verfahren behalten ihre bisherige Zuordnung.

**Modellnamen.** Anzeigename, interner Schlüssel, Name der Modelldatei und Ausgabekürzel haben getrennte Aufgaben. Die Menübezeichnung darf Version und Präzision nennen. Bei einer einzigen verfügbaren Variante genügt im Ausgabenamen der kurze Modellname. Unterscheidende Generationen bleiben erhalten, etwa FLUX.1, FLUX.2 und FLUX.3. Für neue Dreamhild-Ausgaben gelten BeyondReality, RealDream-Anima, DreamShaper, PonyRealism und FLUX.3-Klein. Varianten führen die Gruppe ihres Grundbildes fort. Vor einem Modellwechsel in jedem betroffenen Programm auch gespeicherte Einstellungen, Presets, Modellprüfung, Cache und das erneute Öffnen von Ergebnissen prüfen.

### Ein laufender Auftrag behält seine Einstellungen

Beim Start alle Werte des Auftrags festhalten. Nur Änderungen sperren, die den laufenden Vorgang beeinflussen, Dateien entfernen oder einen unzulässigen zweiten Start auslösen würden. Vorgesehene Pausen, Abbruch, Überwachung und unabhängige Folgeaufträge bleiben bedienbar.

Status und Fortschritt haben feste Plätze. Gold auf dunkler Spur zeigt den Fortschritt. Längere Dateinamen und wechselnde Zeiten verdrängen keine Buttons. Nach Erfolg, Abbruch oder Fehler die Freigaben aus den aktuellen Abhängigkeiten neu berechnen.

### Eingabe und Ausgabe

Eingabe und Ausgabe haben jeweils einen eigenen Pfad und einen eigenen Startordner für die Dateiauswahl. Der Dialog öffnet im zuletzt für diese Aufgabe verwendeten Ordner, auch nach einem Neustart. Bei einer Einzeldatei zählt deren übergeordneter Ordner. Ist der Pfad nicht mehr erreichbar, den nächsten erreichbaren übergeordneten Ordner oder den persönlichen Ordner anbieten. Abbrechen lässt beide Pfade unverändert.

Ein neues Ausgabeziel lässt die Eingabe unverändert. Eine neue Quelle lässt ein selbst gewähltes Ziel unverändert. Nur das automatische Ziel folgt der Eingabe. Bei direkter Texteingabe und bei Auswahl über einen Dialog gelten dieselben Regeln. Ein eigenes Ziel wird direkt verwendet. Zusätzliche Sammelordner mit Programmnamen entfallen. Ergebnisordner entstehen erst bei Bedarf. Bestehende Ordner und Dateien bleiben erhalten.

### ExifTool und Bildmetadaten

Bei Programmen mit ExifTool für jedes neue Paket die aktuelle offizielle Version für das Zielsystem ermitteln. Die ausgewählte Version mit der Prüfsumme des Herausgebers festhalten und einschließlich benötigter Begleitdateien und Lizenzhinweise mitliefern. Ein erneuter Bau desselben Stands verwendet dieselbe geprüfte Version. Eine technisch erforderliche ältere Version vorab begründen und abstimmen. Keine automatische Aktualisierung beim Programmstart.

Bei einer unterstützten Übernahme bleiben Aufnahmedaten wie Datum, Kamera, Objektiv und ursprüngliche Brennweite erhalten. Orientierung, Bildmaße und Farbprofil müssen zum fertigen Bild passen. Alte Vorschaubilder und Containerdaten der Quelle entfallen. Die Quelldatei bleibt unberührt. Ein Fehler bei der Übernahme wird am betroffenen Bild gemeldet. Bereits korrekt erzeugte Bilder bleiben nutzbar.

Für Wanda DDD, DepthTricia und SplatTricia gilt die gemeinsame ExifTool-Übernahme aus JPEG und TIFF für die gewählten Fotoausgaben außer PNG. Die eigene Metadatenbehandlung des Bildencoders bleibt erhalten. Programme mit anderen Quellformaten oder eigenen Vorgaben zur Farbverwaltung behalten diese.

### Downloadfenster

Bei Downloads bleiben Modell, Umfang, Fortschritt und Abbruch erkennbar. Unabhängige Arbeiten dürfen weiterlaufen, soweit das Programm sie bereits unterstützt.

### Status und Fortschritt

Für die Anzeige eines laufenden Auftrags gibt es zwei Grundformen. Die Wahl hängt davon ab, wie viel Platz Dateinamen, Arbeitsschritte und Zeitangaben bei der kleinsten vorgesehenen Fensterbreite benötigen.

**Variante A · Kompakt.** Der aktuelle Arbeitsschritt steht links über dem Fortschrittsbalken. Eine zweite Zeile kann den Dateinamen aufnehmen. Rechts daneben stehen die Aktionen. Diese Aufteilung eignet sich für kurze Meldungen wie bei SplatTricia und DepthTricia.

**Variante B · Volle Breite.** Die erste Zeile zeigt den Arbeitsschritt und bei Serien die aktuelle Position. Rechts bleibt Platz für die Laufzeit. Die zweite Zeile zeigt den Dateinamen oder Angaben zur Übertragung. Darunter erstreckt sich der Fortschrittsbalken über die volle verfügbare Breite. Die Aktionen stehen in einer eigenen Zeile darunter rechts. Diese Aufteilung eignet sich für lange Namen und wechselnde Detailangaben. Wigglinde und Scalerina zeigen Beispiele für die Nutzung der vollen Breite.

**Inhalt und Verlauf.** Die aktuelle Meldung ersetzt die vorherige am selben Platz. Technische Diagnosen gehören ins Protokoll. Bei Bildserien zählt der Balken abgeschlossene Bilder, während die Positionsangabe das aktuell bearbeitete Bild nennt. Bei Downloads beziehen sich Balken und Mengenangabe auf dieselbe Übertragung. Geschwindigkeit und geschätzte Restzeit erscheinen erst bei verwertbaren Messwerten. Bei unbekannter Dauer entfällt eine Prozentangabe. Das Ergebnis bleibt nach Abschluss lesbar. Erfolg, Fehler und Abbruch sind unterscheidbar.

**Geltungsbereich und Prüfung.** Fachlich begründete Sonderfälle wie der geschützte Statusbereich von StereoFine und eigenständige Auftragsverläufe bleiben erhalten. Die Wahl der Grundform allein ändert keine bestehenden Fenster. Im vollständigen Fenster bei Mindest- und Normalgröße prüfen, ob bei langen Namen, wechselnden Zeiten, Abbruch, Fehler und Abschluss die Aktionen sichtbar und an derselben Stelle bleiben. Die Prüfung umfasst die unterstützten Sprachen und unter Windows 100, 125 und 150 Prozent.

## 7. Dreamhild und RestoRenate

Beide Programme behalten die kompakte Schaltfläche „Prompt“ direkt am Editor und die separate Schaltfläche „Prompt-Assistenz …“. Der Menüinhalt folgt der jeweiligen Aufgabe.

| Funktion | Dreamhild | RestoRenate |
| --- | --- | --- |
| Prompt-Menü | Verbessern, Übersetzen, passendes Zurücksetzen, Textbausteine, Fooocus-Stile, Beispiele und eigene Prompts erhalten. | Satzbausteine, Vorlagen und „Prompt speichern …“ erhalten. Vorlagenname oder „Eigener Text“ bleibt sichtbar. |
| Einfügen | Bausteine berücksichtigen Einfügemarke und aktives Feld. Bildmedien gehören in den positiven Prompt. Modellabhängige Negativprompts beachten. | Sätze am Ende mit passendem Zeilenumbruch ergänzen. Danach zum Ende scrollen und den Fokus zurückgeben. Eine gewählte Vorlage ersetzt den Text wie bisher. |
| Assistenz | Anfrage, Chat, Auswahl der Entwürfe und Übernahme bleiben getrennt. Der Haken für den Systemprompt bleibt gold. | Bei Verfahren mit Texteingabe bleiben Anfrage, Entwurf und Übernahme erhalten. Die Assistenz wird über ihren eigenen Button geöffnet. |
| Weitere Funktionen | Prompts, Seed, Varianten und 3D-Brille bleiben für den nächsten Auftrag nutzbar. Anhängen ändert den laufenden Auftrag nicht. | Vorher-Nachher-Vergleich, Referenzbild, Bildausschnitt und unabhängige Ausgabeoptionen behalten ihre jeweilige Bedienlogik. |

**„Prompt“ ist ein Menübutton.** Wie die Assistenz erhält er in Ruhe #181818 und beim Hover #282828 mit goldenem Rahmen. Der goldene Pfeil steht auf derselben Fläche, ohne helleren Hintergrund. Die Höhe folgt der Buttonzeile, die Breite dem Wort „Prompt“ und dem Pfeil. Ein Preset verlängert den Button nicht. Im Menü markiert ein goldener Haken die aktive Vorlage. Einfügemarke und aktives Textfeld bleiben für die gewählte Aktion erhalten.

**Dreamhilds Warteschlange.** „Auftrag anhängen“ übernimmt die goldene Startgestaltung. Die Bestätigung „✓ Angehängt“ ändert keine Breite. Ausführung in Auftragsreihenfolge, keine sortierbaren Köpfe. Leerklick hebt die Auswahl auf. Pause nach Bild, Fortsetzen und „Alles abbrechen“ bleiben eigenständige Aktionen.

**Bildansicht.** In beiden Programmen Zoom, Verschieben, Ergebnisnavigation und LUT-Varianten erhalten. In RestoRenate bleiben Umschalt+Mausrad für Bildregler und Doppelklick zum Zurücksetzen erhalten.

**Dreamhild.** Die Höhe der umfangreichsten regulären Einstellung vor dem ersten Anzeigen messen. Die Ausgangsgröße bei Bedarf innerhalb der Arbeitsfläche anpassen. Kein Größensprung beim späteren Wechsel der Methode.

## 8. Ausnahmen nach Programm

Die folgenden Besonderheiten bleiben erhalten. Sie betreffen die jeweilige Aufgabe und begründen keine Änderung in anderen Programmen. Dreamhild und RestoRenate sind in Abschnitt 7 beschrieben.

### Bildvorschau und Stereoarbeit

| Programm | Was erhalten bleibt und warum |
| --- | --- |
| StereoFine | Start und Abbruch teilen sich unten einen Platz mit Höhe 42. Speichern bleibt separat. Die Pfeiltasten dienen der Justage und behalten ihre kontextabhängigen Funktionen für Zoom und Messung. Horizont, Scheinfenster und Bildgeometrie bleiben unverändert. |
| AnaChroma | Verfahren für die Vorschau und mehrere Verfahren für den Export bleiben unabhängig. Die Auswahl zeigt die Anzahl der Ausgaben. Der nicht blockierende Editor nutzt die Hauptvorschau. CIELab belegt trotz geringerer Rechenauflösung dieselbe Anzeigefläche. |
| Freeda | Gestaltete Rahmen und Beschriftungen gehören zum Ausgabebild. Kein zusätzlicher Stereo-Schwarzrand. Im Ausschnittdialog wechseln P, X und A die Ansicht bei identischem Bildausschnitt. Web- und Druckausgabe bleiben getrennt. |

**Schwarzrand beim Einpassen.** StereoFine und AnaChroma einschließlich Editorentwürfen sowie die entsprechende stereoskopische Vorschau von DiaDoris zeigen das größtmögliche proportional eingepasste Bild mit vollständig sichtbaren rechteckigen Kanten. Für jede Seite in physischen Pixeln gilt `max(16, round(0.03 × angezeigte Bildbreite) + 2)`. Die angezeigte Breite ergibt sich erst aus der Einpassung. Weder die Quellbreite noch die gesamte Panelbreite als Bezugsgröße verwenden. Für 400, 800, 1024 und 1600 px sind 16, 26, 33 und 50 px freizuhalten. Bild und beidseitige Mindestabstände müssen in beiden Achsen passen. Einpassung zentrieren, nur formatbedingte Restfläche und Rundungsspielraum zulassen. Hintergrund #000000. Der Rand macht vorhandene schwebende Scheinfenster sichtbar. Kein Eingriff in 100-%-Ansicht, Justage, Scheinfenster, Bilddaten oder Export. AnaChroma und Freeda behalten Links/Rechts und Bild auf/ab für die Bildnavigation.

### Berechnung, Listen und Medien

| Programm | Was erhalten bleibt und warum |
| --- | --- |
| DepthTricia | Drei Einstellspalten, einzeilige Preset-Information und feste Aktionsleiste mit zwei Buttons à 130 × 42. Abhängige Regler nach der Verarbeitung korrekt freigeben. Tiefenkarten, Stereooptionen und Modellwahl bleiben getrennt. |
| SplatTricia | Drei Spalten mit eigener Wiggle-Ausgabe und PLY-Cache. Beim Löschen temporärer Daten Ergebnisse schützen. Lange Statusangaben dürfen Start und Abbruch nicht verschieben. |
| Wigglinde | Die Diagnose „Tiefenberechnung testen“ bleibt von der Ausgabe getrennt. Kompakte Zeilen nur als Ganzes ändern. Wiederhergestellte Eingabepfade starten keine Verarbeitung. |
| TransCora | Bild- und Videoliste behalten Sortierung, Hover und Mehrfachauswahl. Änderungen betreffen markierte Dateien oder ohne Auswahl die Vorgaben für neue Dateien. Pause nach Datei und Fortsetzen bleiben erhalten. |
| Scalerina | Ergebnisüberschriften bleiben gold und ohne Sortier-Hover. Leerklick hebt die Auswahl auf. Die Zeitachse behält ihre Tastatursteuerung. Pause und Abbruch haben eigene Buttons. |
| DiaDoris | Verstellbare Vorschau, Spuren, Drag-and-drop und Titeleditor behalten ihre eigene Bedienung. Leertaste für Wiedergabe nur im passenden Kontext. Titeltiefe und Ebenenfolge bleiben erhalten. |
| AnaglyphBatch | Keine grafische Oberfläche. Deutsche und englische Batchdatei, Drag-and-drop, numerische Mehrfachauswahl und bisherige Ausgabeordner bleiben erhalten. |

## 9. Prüfung vor einer Übernahme

Bei Änderungen an Schriften gelten zusätzlich die Vergleichsprüfungen in Abschnitt 5. Im Protokoll die betroffenen Textgruppen und die wirksame Systemschrift vermerken.

Diese Prüfliste ist für spätere Änderungen vorgesehen. Der Plan dokumentiert keine bestandene Paketprüfung. Für jeden Prüffall sind Programmversion, Plattform, Sprache, Skalierung und Ergebnis zu vermerken.

| Prüffall | Woran die Prüfung bestanden ist |
| --- | --- |
| 01  Fensterstart | Frisch entpacktes Paket mit und ohne gespeicherte Einstellungen öffnen. Ab dem ersten sichtbaren Bild bleiben Außenmaße und interne Kanten stabil. Keine helle Titelleiste, kein leeres Zwischenfenster. Dialog verschieben, schließen, erneut öffnen und nach einem Neustart vergleichen. |
| 02  Full HD | 1920 × 1080 bei 100 %, 125 % und 150 % prüfen. Bei 100 % passen alle regulären Einstellungen ohne neue Scrollleiste. Bei größerer Skalierung bleiben sämtliche Aktionen erreichbar. Tatsächliche Arbeitsfläche und Mindestgröße prüfen. |
| 03  Sprache und Inhalt | Deutsch und Englisch, kurze und längste Namen, volle Liste und leere Ansicht. Auswahlfeld und geöffnetes Menü zeigen vollständige eingebaute Namen. Kein Verrutschen beim Wechsel von Modell, Sprache oder Verfahren. |
| 04  Maus und Fokus | Tab in beiden Richtungen, Leertaste und beide Enter-Tasten prüfen. Zeiger auf das Tastaturziel und wieder weg bewegen. Bei weiterhin aktiver Tastaturkennzeichnung kehrt der Fokus sichtbar zurück. Sperren beendet beide Hervorhebungen. Keine Doppelauslösung. |
| 05  Auswahl | Ein gesetzter Wert trägt den Haken auch nach erneutem Öffnen. Kategorie, Presetwechsel und Zurücksetzen prüfen. Mehrfachauswahl bleibt korrekt. Inaktive Tabellenköpfe reagieren nicht wie Sortierbuttons. Farben von Kopf und Auswahl sowie die tatsächliche Zeilenhöhe getrennt prüfen. |
| 06  Dialoge | Jeweils erstes und erneutes Öffnen prüfen, insbesondere Downloads, PNG-Auswahl, Prompt-Assistenz und Preseteditoren. Escape, Bestätigung und Fokusrückgabe prüfen. Das Hauptfenster bleibt stabil. |
| 07  Verarbeitung | Erfolg, Abbruch, Pause, Fortsetzen und Fehler soweit vorhanden prüfen. Eingaben für Folgeaufträge verändern keinen laufenden Auftrag. Nach Abschluss stimmen Sperren, Auswahl und gespeicherte Werte. |
| 08  Bild und Ausgabe | Passende Sonderfälle aus den Abschnitten 7 und 8 prüfen. Zoom, Rand, beide Halbbilder, Vorschau, Export, Pfade, Metadaten und Originaldateien vor und nach einer reinen Oberflächenänderung vergleichen. |
| 09  Seitenleiste | Anfang, Mitte und Ende mit Mausrad und Tab prüfen. Beide Linien bleiben sichtbar und bündig, auch ohne Scrollbalken. Kopf und Fuß stehen fest. |
| 10  Prompt und Abbruch | „Prompt“ und Assistenz in Ruhe vergleichen. Pfeil, Einfügen, Haken und Fokus prüfen. Abbruch mit Maus, Tastatur und beidem testen. Dialogabbruch bleibt neutral. |

**Prüfprotokoll.** Je Fall „bestanden“, „Abweichung“, „offen“ oder „nicht anwendbar“ festhalten. Bei Abweichung die betroffene Ansicht und den auslösenden Schritt dokumentieren. Eine unbeabsichtigte Änderung an einer anderen Funktion gilt als Fehler.

**Prüfumfang.** Windows zuerst am ausgelieferten Programmformat prüfen, danach die jeweils unterstützten Linux- und macOS-Pakete. Start und Dialoge als kurze Bildfolge erfassen. Ein einzelnes Endbild kann ein Aufblitzen oder Verrutschen nicht ausschließen.

### Abnahme von Feldern, Hinweisen und Skalierung

- Vor jedem Klick auf ein scrollbares Element den sichtbaren Ausschnitt und das tatsächlich getroffene Element am Pfeil prüfen. Ein aufgezeichnetes Rechteck allein genügt nicht. Verdeckt eine feste Fußleiste das Feld, zuerst gezielt in Sicht bringen. Öffnen, sichtbare Grenzen jeder Menüebene, unveränderte Wahl nach Escape und Rückkehr des Fokus getrennt bestätigen.
- Die drei festen Skalierungen in beiden Sprachen und den laufenden Wechsel 100 → 125 → 150 → 100 % prüfen. Zusätzlich zwischen zwei Monitoren mit verschiedener Skalierung wechseln. Sichtbarkeit im Arbeitsbereich sowie exakte Rückkehr zur vorherigen normalen Größe und Position getrennt bewerten. Zwischenzeitliche manuelle Änderungen haben Vorrang. Maximierte oder minimierte Fenster und die Reihenfolge im Vordergrund schützen.
- Hinweise über dunklen Flächen, an allen Bildschirmrändern und bei langem Text testen. Schnellen Zielwechsel, Klick, Tab, Escape, Fensterwechsel, Scrollen im Langtext und Schließen vor Ablauf des Timers prüfen. Fokus, Zwischenablage, bestehende Kürzel und laufende Aufträge schützen.
- Die erreichbare letzte Zeile, lange Namen, beide Sprachen, Leerlauf, gesperrte Optionen und aktive Aufträge am entpackten Paket prüfen. Vergleiche mit der Werkzeugvorgabe beziehen sich auf das gemessene jeweilige Systemthema.

> **Was bis zur Erprobung offen bleibt**
> Dreamhilds Startmaße, den tatsächlichen Textplatz der Sprachwahl und die Zeilenhöhe bei jeder unterstützten Schrift im fertigen Paket prüfen. Weitere Ausnahmen jeweils mit Funktion, Grund und Prüffall festhalten.

## 10. Hover und Tastaturfokus

Bei Start und Abbruch ist der normale Rahmen gleich stark. Die Funktion bestimmt die Farbe. Jede Abbildung zeigt denselben Button mit unveränderten Außenmaßen.

| Aufgabe | In Ruhe | Mit Mauszeiger |
| --- | --- | --- |
| Vorgang abbrechen | 2 px Rot auf dunkler Fläche. | Fläche und Rand #944545, Schrift #F2F2F2. |
| Start oder Auftrag anhängen | 2 px Gold und hellgoldene Schrift. | Vollständig hellgoldene Fläche mit dunkler Schrift. |
| Eingabe im Dialog verwerfen | Neutraler Button mit heller Schrift. | Dunkle Hover-Fläche und 2 px goldener Rand. |

### Wie die Zustände zusammenspielen

**Maus und Tastatur.** Steht der Zeiger über dem fokussierten Button, wird nur der Hover gezeigt. Die Tastatur bedient weiterhin das fokussierte Element. Verlässt der Zeiger den Button, erscheint die gestrichelte Linie wieder, sofern der Fokus dort geblieben und die Tastaturkennzeichnung noch aktiv ist. Liegt der Zeiger über einem anderen Button, bleibt das Tastaturziel sichtbar.

**Abbruch angefordert.** Sobald kein weiterer Abbruch möglich ist, entfällt die Hervorhebung. Bestehende Statusmeldungen und die Unterschiede zwischen sofortigem Abbruch und „Nach Bild stoppen“ bleiben erhalten.

**Dialoge und Wartung.** Ein Dialogbutton, der nur schließt oder Eingaben verwirft, bleibt neutral mit goldenem Hover-Rahmen. Bereits rote Wartungsaktionen wie „Temporäre Dateien löschen“ erhalten dieselbe schlichte Hover-Fläche. Das ändert keine Funktion oder Rückfrage.

> **Prüfung im fertigen Programm**
> Bei gemeinsamem Button wechselt „Start“ unter dem Zeiger sofort zu rotem „Abbrechen“. Bei getrennten Buttons wie in DepthTricia wird „Start“ gesperrt und „Abbrechen“ verfügbar. Gedrückthalten der Starttaste darf keinen Abbruch auslösen.

## 11. Schrittweise Umsetzung

Je Programm eine neue Version erstellen. Bestehende Versionen bleiben unverändert.

### Die drei ersten Programme

| Reihenfolge | Erster Schritt | Besonders prüfen |
| --- | --- | --- |
| 1  DepthTricia | Nur die Zustände der Buttons und Checkboxen erproben. Das Fenster bleibt bei 1280 × 880. | Separate Buttons für Start und Abbruch, gesperrte Regler und neutraler Dialogabbruch. Drei Spalten und Fußleiste bleiben stehen. |
| 2  StereoFine | Dieselben Zustände übernehmen. Anschließend die Seitenleiste prüfen und 850 mit 860 Höhe vergleichen. | Gemeinsamer Platz für Start und Abbruch, beide Trennlinien, 340 Breite und schwarzer Vorschaurand. Keine Verschiebung beim Start. |
| 3  RestoRenate | Das Muster auf die vorhandenen ttk-Buttons übertragen. Den dunklen Prompt-Button beibehalten. | Einfügen, Vorlagen und Assistenz, Vergleichsansicht und unabhängiges Stoppen. Keine neue Scrollleiste bei 1280 × 860. |

### Pro Programm in getrennten Schritten

**1  Ausgangszustand sichern.** Version, Anzeige und Eingaben festhalten. Start und Dialoge aufzeichnen. Nur belegte Abweichungen vom Standard bearbeiten.

**2  Zuerst Farben und Bedienzustände.** Ecken, Hover, Fokus, Haken und Sperren getrennt vom Layout ändern. Gemeinsame Farbwerte und Maße mit den vorhandenen GUI-Bibliotheken umsetzen.

**3  Dann Maße und Start prüfen.** Die längsten deutschen und englischen Texte messen. Nur erforderliche Maße anpassen. Den Startablauf nur bei nachweisbaren Problemen ändern.

**4  Vergleichen und entscheiden.** Windows-Testpaket nach Abschnitt 9 prüfen. Gleiche Szenen vor und nach der Änderung zeigen. Jede ungewollte Abweichung zurücknehmen. Anschließend die übrigen unterstützten Plattformen prüfen.

### Danach die verwandten Programme

| Gruppe | Schwerpunkt |
| --- | --- |
| SplatTricia und Wigglinde | Spalten, kompakte Zeilen und erreichbare Aktionsleiste. |
| AnaChroma und Freeda | Feste Linien, Scrollverhalten und jeweilige Bildränder. |
| Dreamhild | Prompt, Anhängen, Warteschlange und beide Höhenfälle. |
| TransCora, Scalerina und DiaDoris | Listen, Reiter, Zeitachsen und Tastatursteuerung getrennt prüfen. |

> **Nach den drei Testfassungen**
> Die Ergebnisse vergleichen, die Referenz bei Bedarf ergänzen und anschließend die weiteren Programme einzeln umstellen. Veröffentlichungen gesondert entscheiden.

## 12. Versionsplan für die Programmreihe

Die Ausgangsversionen stammen aus dem geprüften Quellcode. Die Zielnummern sind Vorschläge. Vor jedem Arbeitsbeginn den aktuellen Stand und bereits belegte Versionen prüfen.

| Nr. | Programm | Ausgang | Ziel | Schwerpunkt der Prüfung |
| --- | --- | --- | --- | --- |
| 01 | DepthTricia | 1.0 | 1.1 | Getrennte Aktionen, Regler, drei Spalten |
| 02 | StereoFine | 1.5 | 1.6 | Aktionswechsel, feste Linien, Bildrand |
| 03 | RestoRenate | 1.7 | 1.8 | Prompt-Menü, Assistenz, Bildvergleich |
| 04 | SplatTricia | 1.1 | 1.2 | Mindesthöhe, Fußleiste, Wiggle-Ausgabe |
| 05 | Wigglinde | 1.1 | 1.2 | Kompakte Zeilen und Diagnose |
| 06 | AnaChroma | 1.1 | 1.2 | Seitenleiste, Vorschau, Mehrfachauswahl |
| 07 | Freeda | 1.3 | 1.4 | Seitenleiste, Rahmen, Bildausschnitt |
| 08 | Dreamhild | 1.2 | 1.3 | Beide Bildmodi, Anhängen, Prompt und Chat |
| 09 | TransCora | 1.2 | 1.3 | Reiter, sortierbare Listen, Mehrfachauswahl |
| 10 | Scalerina | 1.1 | 1.2 | Ergebnisliste, Zeitachse und Pause |
| 11 | DiaDoris | 0.1 | 0.2 | Vier Spuren, Titeleditor und Vorschau |

DiaDoris bleibt im Testzyklus. AnaglyphBatch hat keine grafische Oberfläche und benötigt für diesen Schritt keine neue Version. Der Plan legt keine Veröffentlichungstermine fest.

### Eine zentrale Fassung für alle Programme

Die Markdown-Fassung führt Regeln, Ausnahmen und Prüfanforderungen. Bei Abweichungen zur älteren PDF gilt diese Fassung. Bei jeder Änderung Datum, Grund und betroffene Programme festhalten. Pro Projekt genügen der Verweis auf den angewandten Stand und die begründeten Besonderheiten.

Für jede Zielversion den vorhandenen Entwicklungszweig prüfen und wiederverwenden. Fehlt er, nach dem Abgleich einen gemeinsamen Zweig `development/<Version>` verwenden. Die veröffentlichte Fassung und frühere Wartungszweige bleiben bis zu gesonderten Entscheidungen unberührt.

### Erst am Ende über einen GUI-Wechsel entscheiden

Je Programm festhalten, welche Regeln sich mit Tk, ttk und CustomTkinter zuverlässig erfüllen lassen, welche Sonderlösungen nötig waren und welche Probleme bei Skalierung, Tastatur, Fensterstart oder Paketbau übrig bleiben. Auch den Aufwand für Wartung und Tests erfassen.

> **Entscheidung nach allen elf Programmen**
> Wenn sich die Regeln zuverlässig einhalten lassen, spricht das für die bestehende Technik. Bleiben wiederkehrende, technisch bedingte Probleme, dieselben Prüffälle mit einer alternativen GUI erproben und den Nutzen gegen den Umstellungsaufwand abwägen.

**Ausblick.** Für einen möglichen Vergleich mit Qt genügt zunächst ein getrenntes Musterformular mit identischen Feldern. Startzeit, Paketgröße, Skalierungswechsel, Tastaturbedienung und sichtbare Zeilen auf Full HD bilden die Vergleichsgrundlage. Ein späteres experimentelles Comfy-DDD kann mit einer regulären Spalte, einer Hauptaktion und klarer Statusanzeige beginnen. Das ist keine Entscheidung über einen Technikwechsel oder eine Veröffentlichung.

## Programmordner und Projektstruktur

Für die elf Desktopprogramme und AnaglyphBatch gelten die Regeln im eingangs festgelegten Umfang. Bei einer Änderung bleibt der Ausgangsstand als Git-Revision nachvollziehbar. Ältere Standardfassungen stehen in der Versionsgeschichte. Die verbindliche Fassung enthält auch die Prüfregeln und die F1-Ergänzung.

### Sieben Schritte pro Programm

1. Vor dem Umbau die gemeinsame Fassung und die fachlichen Ausnahmen festlegen.
2. Im Entwicklungszweig Einstiegspunkt, Ressourcen, Ablage beim ersten Start, gespeicherte Daten, Exportziele und Bauverfahren erfassen. Vorherigen Stand für den Vergleich festhalten.
3. Persönliche Daten von mitgelieferten Ressourcen, technischen Protokollen und temporären Dateien trennen. Programme aus verschobenen Ordnern mit Leerzeichen und Umlauten starten. Einstellungen, Vorlagen und fortsetzbare Aufträge erneut öffnen.
4. Beide Bedienungsanleitungen auf identische Funktionen, Versionen, Verweise und Dateinamen prüfen. In jedem entpackten Paket mit den Quellen vergleichen.
5. Quellcode, Tests, Werkzeuge, Dokumentation und Abhängigkeiten nach Aufgabe ablegen. Vor dem Entfernen früherer Wege auch dynamische Importe, Worker, Prüfungen und Plattformskripte kontrollieren.
6. Dieselben fachlichen Tests vor und nach dem Umbau ausführen. Pfade, Ausgabeformate, Benennung, Reihenfolge, Farben, Bittiefen und optional erzeugte Unterordner vergleichen. Auswahl, Abbruch, Schließen und Wiederöffnung einbeziehen.
7. Je angebotenem Betriebssystem das fertige Paket auf Inhalt, Start, Bedienung und Ressourcen prüfen. Im Windows-Test 100, 125 und 150 Prozent in beiden Sprachen einbeziehen. Fehlende Plattform-, Geräte- oder Inferenznachweise ausdrücklich offen lassen. Die Paketprüfung erteilt keine Freigabe zur Veröffentlichung.

### Portable Ablage

- Neben dem Startprogramm stehen `README_DE.md`, `README_EN.md` und die bestehende Programmlizenz als `LICENSE.txt`, soweit eine solche vorliegt. Drittanbieterhinweise unter `licenses/` sammeln. Verbindliche mitgelieferte Lizenzpfade beibehalten, wenn Abhängigkeiten sie voraussetzen. Quellcodebeigaben und ausführbare Werkzeuge bleiben erreichbar.
- Portabler Stamm ist der Programmordner, auf macOS der Ordner neben dem App-Paket. In das App-Paket gehören ausschließlich mitgelieferte Daten. Schreibgeschützte Installationen und benutzergewählte Ziele berücksichtigen. Keine veränderlichen Daten in `_internal/`.
- Einstellungen als `settings.json` direkt im Stamm. Eigenständige Vorlagen in `presets/` und `prompts/`. Spezialisierte Daten wie eigene Logos, Projektwiederherstellung und getrennte Fotoeinstellungen behalten ihre Funktion. Dateien und Verzeichnisse nur bei Bedarf anlegen. Technische Ordnernamen bleiben englisch und unabhängig von Sprache und Programmversion.
- Modelle in `models/`, nachinstallierte Laufzeiten in `runtime/`, Werkzeuge in `tools/`, fortsetzbare Übertragungen in `downloads/`, interne Arbeitsdaten in `work/`. Gebündelte Ressourcen und Laufzeiten dürfen im internen Paketbereich bleiben. Adapter verwenden die vom jeweiligen Backend benötigte Struktur.
- Dreamhild speichert die aktive Unterhaltung mit Eingabe und Entwürfen in `chat/session.json`. Nur ein bestätigter neuer Chat oder das bestätigte Zurücksetzen verwirft den bisherigen Chat. RestoRenate führt den manuell löschbaren Auftragsverlauf unter `history/jobs.jsonl`. Nach Bestätigung auch die Zuordnung im Arbeitsspeicher leeren. Originale und Ergebnisse bleiben erhalten.
- Unter `logs/` nur eigene technische Protokolle nach 24 Stunden ohne Änderung bereinigen. Keine unbekannten Dateien, Verknüpfungsziele, persönlichen Daten, wiederverwendbaren Modelle, unvollständigen Übertragungen oder pausierten Aufträge entfernen. Entbehrliche temporäre Daten nach erfolgreichem Abschluss entfernen. Kein automatischer Import aus früheren Ablagen und keine Löschung früherer Nutzerdaten. Vor dem Umstieg die geänderten Pfade dokumentieren.

### Ausgabeordner bleiben erhalten

Bestehende Standardziele und benutzerdefinierte Ausgabeordner beibehalten. `output/` genau dort verwenden, wo das jeweilige Verfahren es vorsieht. Kein zusätzlicher Sammelordner. Die folgende Liste bezeichnet mögliche Pfade, keine Aufforderung, leere Verzeichnisse anzulegen.

| Programm | Zu erhaltende Struktur |
| --- | --- |
| AnaglyphBatch | Programmordner mit beiden BAT-Einstiegen, `tools/`, `output/` einschließlich relativer Eingabeordner und `output/tmp/` für eigene temporäre Dateien. |
| AnaChroma | Relative Ordner der Eingabebilder im Ziel. |
| DepthTricia | `sbs/`, `cross/`, `anaglyph/`, `depth_maps/` und `_temp/`. |
| DiaDoris | Gewählter Projekt- und Exportpfad. Temporäre Zwischenmedien bleiben getrennt. |
| Dreamhild | Bildgruppen und Varianten direkt im Ziel. Reservierungen schützen parallele Schreibvorgänge. |
| Freeda | Relative Eingabestruktur. Web- und Druckausgabe im Dateinamen unterscheiden. |
| RestoRenate | Ergebnisse, Kopien und LUT-Varianten am gewählten Ziel. |
| Scalerina | Videodateien im Ziel. `.scalerina-resume-<ID>/` mit Auftragsabschnitten für die Fortsetzung erhalten. |
| SplatTricia | `sbs/`, `cross/`, `anaglyph/`, `depth_maps/`, `_temp/`, `wiggle/` mit eigenen `…_frames/` für PNG-Folgen. |
| StereoFine | `sbs/`, `cross/` und `anaglyph/`. Die Begleitdateien in `_stereofine/` gehören zur Eingabe. |
| TransCora | Relative Quellordner bei Foto- und Videostapeln entsprechend der Auswahl, getrennte Halbbilder und verfahrensbedingte Medienstrukturen. |
| Wanda DDD | Automatisch `output/` im Eingabeordner oder direkt das gewählte Ziel. Darin je nach Auswahl `sbs/`, `cross/` und `anaglyph/`. |
| Wigglinde | `wiggle/` mit eigenen `…_png/` für Bildfolgen, `depth_maps/` samt Zuordnungsdaten und `_temp/`. |

### Quellcode und Bedienungsanleitungen

Im Projektstamm stehen `README.md` auf Englisch und `README_DE.md` auf Deutsch, die vorhandene Lizenz, Projektregeln sowie erforderliche Konfigurations- und Einstiegsdateien. `src/<programmname>/` enthält den Programmcode, `assets/` feste Ressourcen, `tests/` Prüfungen, `scripts/` Bau- und Wartungsskripte, `.github/workflows/` die Automatisierung. Je nach Bedarf `native/`, `vendor/`, `examples/`, `licenses/`. Eigenständige native Komponenten und deren Quellen zusammenhalten.

Die einzige aktuelle gemeinsame Norm liegt in `docs/standards/`, Versionshinweise in `docs/releases/`, die zwei Paket-Anleitungen in `docs/portable/`. Je Sprache dieselben Inhalte in derselben Reihenfolge mit Programmnamen und Version, Funktionsumfang, Voraussetzungen, Start, ersten Schritten, Bedienung, Formaten, Modellen und Downloads, Datenablage, Tastenkürzeln, Fehlerbehebung, Lizenzen und Quellen. Sachlich unzutreffende Abschnitte weglassen. Die Bezeichnungen der Oberfläche verwenden. F1 bleibt eine kurze Bedienhilfe. Keine dritte Anleitung, alte Entwicklungsanweisungen, Testdaten oder persönlichen Dateien im Paketstamm.

### Paketinhalt und Bereinigung

Für alle Programme gilt diese Regel bereits bei privaten Testständen, portablen Paketen und Aktualisierungen. Sie gilt auch für experimentelle Programme wie DDD-Test. Fehlende grafische Oberfläche oder eine abweichende Paketform ändern die Prüfung des Lieferumfangs nicht.

1. Nur vereinbarte Funktionen ausliefern. Für jeden neuen Bestandteil vor der Aufnahme Zweck, Herkunft, Zielpfad und plattformspezifischen Bedarf prüfen. Zusätzliche Funktionen, technische Alternativen auf Vorrat und dauerhaft mitgelieferte Diagnosewerkzeuge erfordern eine ausdrückliche Vereinbarung.
2. Ersetzte Verfahren vollständig zurückverfolgen. Ungenutzte Implementierungen, Verzweigungen, Abhängigkeiten, Downloads, Modelle, Einstellungen, Übersetzungen und Anleitungen gemeinsam entfernen. Auf dynamische Aufrufe, Unterprozesse und zugesagte Kompatibilität achten. Unsichere Funde mit Beleg und möglicher Auswirkung zur Entscheidung vorlegen. Ein fehlender statischer Import allein rechtfertigt keine Löschung.
3. Prüfungen, Hilfsprogramme für die Entwicklung, Vergleichsskripte, Versuchsstände und Prüfberichte außerhalb des ausgelieferten Programms halten. Für frühere Fassungen die Versionsgeschichte verwenden. Keine Sicherungskopien, Git-Metadaten, Arbeitsergebnisse, persönlichen Einstellungen oder selbst erzeugten Caches beilegen. Erforderliche Lizenzhinweise, zugehörige Quellen, notwendige Bauanweisungen und Laufzeitwerkzeuge erhalten. Ausnahmen eng begrenzen und begründen.
4. Eine versionierte Positivliste je Programm, Paketart und Zielsystem führen. Gemeinsame Einträge dürfen zusammengefasst werden. Auch Unterordner, Quellbeigaben, Laufzeiten, Zusatzpakete und Modelle prüfen. Abhängigkeiten und Modelle nur bei belegter Verwendung aufnehmen. Bei großen Laufzeiten geprüfte Dateilisten aus einer nachvollziehbaren Referenz verwenden. Eine automatisch aus dem gerade geprüften Paket erzeugte Liste ist keine Freigabe. Neue Einträge und Versionswechsel anhand der Differenz prüfen.
5. In einem leeren Arbeitsordner bauen. Vor dem Verpacken und am fertigen Archiv die relativen Pfade prüfen. Unerwartete Dateien, fehlende Pflichtbestandteile, doppelte Ziele, unzulässige Pfade und unvereinbare Dateitypen lassen die Prüfung scheitern. Die vorhandenen Vergleiche von Inhalten, Lizenzen und Prüfsummen bleiben bestehen. Die Prüfung verändert weder das geprüfte Archiv noch eine vorhandene Installation.
6. Bei Aktualisierungen eine frische Installation mit dem aktualisierten Vorgänger vergleichen. Für die vom Programm gelieferten Dateien müssen Pfade und Inhalte übereinstimmen. Änderungen an eigenen Vorlagen, eigenen Dateien und sonstigen Nutzerdaten gesondert absichern. Nur bekannte unveränderte Altdateien dürfen im freigegebenen Aktualisierungsverfahren entfernt werden. Bei Konflikten abbrechen oder die betroffenen Dateien unverändert melden.
7. Gegenproben mit zusätzlichen Dateien am Stamm und tief im Paket, fehlenden Pflichtdateien, falschen Archivpfaden sowie verbliebenen Altdateien nach einem Update ausführen. Die Prüfung muss den jeweiligen Fehler benennen und fehlschlagen. Das Ergebnis getrennt nach Quellprüfung, Paketprüfung, Aktualisierung und nativem Start festhalten. Jede nicht geprüfte Plattform oder Paketvariante bleibt offen. Der Erfolg einer Prüfung erteilt keine Erlaubnis zur Veröffentlichung.


## P1 · Dateien zwischen den Programmen weitergeben

Alle Programme mit Fotoeingabe müssen JPEG 90 und 95 mit 4:4:4, PNG und TIFF mit 8 und 16 Bit je Kanal, AVIF als Einzelbild und beide WebP-Varianten lesen. Für die Stapelauswahl, direkt geöffnete Dateien, Vorschau und Verarbeitung gelten dieselben Formate. Dazu gehören die Endungen .jpeg und .tiff und deren Großschreibung. Die Fachfunktion bleibt maßgeblich. Eine Full-SBS-Anwendung benötigt zwei korrekt angeordnete Halbbilder. Ein 16-Bit-Tiefenbild ist kein Farb-Stereopaar.

- Farbmuster mit 65 536 Abstufungen in PNG und TIFF ohne Zwischenkonvertierung prüfen. StereoFine bewahrt die Originalwerte im Master, AnaChroma im hochpräzisen Rechenweg und DepthTricia für das Farbrendering bei 16-Bit-Ausgabe. Modell- und Anzeigewege dürfen eine getrennte 8-Bit-Kopie verwenden. Eine höhere Ausgabebittiefe stellt verlorene Quellwerte nicht wieder her.
- 8-Bit-Arbeitswege verwenden den ganzen Tonwertbereich und lassen das Original unverändert. RGB16 wird im 8-Bit-Decoder auf das obere Byte abgebildet. Bei 16-Bit-Graustufen vor der RGB-Umwandlung skalieren. Die Prüfungen umfassen Schwarz, Mitteltöne, Weiß, Kanalreihenfolge, Farbraum, Orientierung und Transparenz passend zur Zielaufgabe. Keine neue 32-Bit-Option.
- TIFF mit LZW aus den eigenen 8-Bit-Exporten, Deflate und unkomprimierte TIFFs getrennt prüfen. Das Öffnen der Vorschau ersetzt die Probe mit Export nicht.
- Bei Animationen zwischen Einzelbild und Bildfolge unterscheiden. Nie stillschweigend nur Bild eins übernehmen. In Videoeingaben MP4, GIF, animiertes AVIF und die nummerierten PNG-Folgen der Wiggle-Ausgabe mit definierter Bildrate prüfen. Datum und Dateisystemreihenfolge bestimmen die Bildrate nicht. Ein Durchlauf, Dauer, Bildreihenfolge, letzte Ansicht, Abbruch, erneutes Öffnen und unvollständige Folgen sind eigene Prüfungen. Bei Fotos Animationen verständlich abweisen. ISO und stereoskopische Blu-ray-Daten bleiben spezialisierten Eingaben vorbehalten.
- Für jeden neuen Stand echte Ausgabedateien wieder einlesen. Geprüfte Quellmodule, fertige Pakete und reale Geräteversuche getrennt ausweisen. Ein lesbarer Dateiname genügt nicht.

## P1 · F1-Hilfe, Schrift und Scrollleisten

Die Mindesthöhe eines Eintrags beträgt 30 logische Pixel mit 28 Pixeln regulärer Höhe und je einem Pixel Reserve oben und unten. Bei 125 und 150 Prozent sind das rund 38 und 45 Pixel. Bei Bedarf wächst nur der betreffende Eintrag. Es gelten 4 Pixel unter der Abschnittsüberschrift, 8 Pixel zwischen benachbarten Bereichen, 12 Pixel seitlicher Innenrand und 16 Pixel zwischen Kürzel und Erklärung sowie beim Gruppenwechsel einschließlich Trennlinie. Die reguläre Schrift entspricht 13 Pixeln oder einer vergleichbaren Systemschrift.

Kürzel sind fett, hellgolden und rechtsbündig. Erklärungen beginnen linksbündig auf derselben ersten Grundlinie. Schriftaufstieg und Zeilenhöhe messen. Keine pauschale Korrektur um einen Bildpunkt. Bei voneinander unabhängigen Abschnitten bemisst sich die Kürzelspalte je Abschnitt. Kurze Hilfen benötigen beim normalen Öffnen weder Umbruch noch Scrollleiste. Zusammengehörige Tastennamen zusammenhalten. Erst zwischen Alternativen umbrechen. Bei Platzmangel Gruppen untereinander anordnen. In beiden Sprachen Tastaturbedienung und letzte Zeile bei 100, 125 und 150 Prozent prüfen.

Den Platzbedarf vor dem ersten sichtbaren Fensterbild bei voller Breite messen und den endgültigen Umbruch vor dem Einblenden abschließen. Beim ersten und erneuten Öffnen die Anfangsphase ab dem ersten sichtbaren Bild prüfen. Die Scrollleiste erst bei realem Überlauf einblenden. Bei wieder ausreichender Fläche die volle Breite freigeben. Dunkle Spur #181818, Griff #555555, bei Hover #737373, beim Ziehen #808080, gesperrt #282828. Vorhandene Pfeile sind hellgolden, gesperrt grau. Bei erzwungenem Überlauf auch die tatsächlich gezeichnete Spur, Pfeile, Mausrad, Ziehen und letzte Zeile prüfen. Bei 100, 125 und 150 Prozent auf Deutsch und Englisch öffnen, verkleinern, vergrößern und erneut öffnen.

Helle Abschnittstitel fett setzen. StereoFine dient als Referenz für den Zeilenabstand. Bei mehreren Zeilen das Kürzel der ersten Textzeile zuordnen. In Dreamhild und RestoRenate für Prompt- und Presetnamen 400 px nutzbare Breite und mindestens 28 px Höhe anstreben. Auf schmalen Bildschirmen die Breite begrenzen, ohne die Zeichenzahl einzuschränken.

## P2 · Überholte Gestaltung entfernen

Für Rahmen und Eingaben gelten eckige Konturen. Die Kontrollkästchen behalten durchgängig 2 Pixel Radius. Abstände und Konturen getrennt behandeln. Keine Änderungen an Schiebereglern, Bildmasken, Vorschaugeometrie oder gespeicherten Werten.

Vor einer Entfernung auch dynamische Namen, Importe, Paketlisten, Tests, Vorlagen und Übersetzungen prüfen. Tote Bezeichner und doppelte Zustandslogik entfernen. Prüfungen müssen die verwendete Implementierung erfassen. Historische Fassungen bleiben über Git nachvollziehbar. Lokale Kopien für eigenständig startende Programme werden bei jeder Änderung gemeinsam verglichen.

## Gemeinsame Bedienregeln

### Sicherheitsabfrage beim Zurücksetzen

Vor dem dauerhaften Zurücksetzen von Programmeinstellungen ist eine Sicherheitsabfrage erforderlich. Sie nennt den betroffenen Umfang und gegebenenfalls Folgen wie den Verlust ungespeicherter Eingaben, das Löschen des Chatverlaufs oder einen Neustart. Eigene Dateien und gespeicherte Vorgaben nur erwähnen, wenn ihre Behandlung für die Entscheidung wichtig ist.

Die neutrale Aktion „Abbrechen“ steht links und ist vorausgewählt. Rechts bestätigt „Zurücksetzen“ die angekündigte Änderung. Erst die ausdrückliche Bestätigung darf Werte ändern oder speichern. Abbrechen, Escape und das Schließen des Fensters lassen die bisherigen Einstellungen unverändert. Die Abfrage folgt dem gemeinsamen Dialogstil und der gewählten Sprache.

In einem Einstellungsdialog darf „Standardeinstellungen“ ohne zusätzliche Rückfrage die sichtbaren Felder auf ihre Vorgaben setzen, sofern dies nur den Entwurf ändert. Erst „Übernehmen“ speichert. Abbrechen, Escape und Schließen verwerfen den Entwurf. Die Regel betrifft keine einzelnen Bildkorrekturen, Ansichten oder Vorschauen.

**Prüfung.** Mit abweichenden Einstellungen in beiden Sprachen zuerst alle drei Abbruchwege und anschließend die Bestätigung prüfen. Den gespeicherten Zustand jeweils nach einem Neustart kontrollieren. Bei einem Einstellungsdialog zusätzlich prüfen, dass vor „Übernehmen“ nichts gespeichert wurde.

### Verbindliche Reihenfolge der Ausgabeoptionen

Für alle Programme gilt die folgende Reihenfolge innerhalb der jeweiligen Auswahl. Funktionen ohne Unterstützung im aktuellen Programm oder Modus entfallen. Die Reihenfolge gilt auch für Zusammenfassungen, Dateinamenzusätze und die Tastaturnavigation. Eine Änderung der Listenposition darf weder Voreinstellungen noch gespeicherte Werte oder die Zuordnung zum Encoder ändern.

1. SBS, Anaglyph, Kreuzblick, Tiefenkarte, Wiggle, anschließend Dateinamen. In der Tricia-Reihe bietet ausschließlich SplatTricia Wiggle an. Bei Anaglyph stehen Farbe und Graustufen vor der Formatwahl. SBS beginnt mit JPEG 95, Anaglyph ist in Farbe mit JPEG 90 aktiviert. Kreuzblick ist ausgeschaltet und verwendet zunächst JPEG 90.
2. Fotos in der Reihenfolge JPEG 90 · 4:4:4, JPEG 95 · 4:4:4, PNG · 8 Bit, PNG · 16 Bit, TIFF · 8 Bit, TIFF · 16 Bit, AVIF, WebP Standard, WebP verlustfrei. In einem getrennten Qualitätsfeld folgt 95 auf 90. Eine 16-Bit-Farbausgabe setzt einen geprüften hochpräzisen Verarbeitungsweg voraus. Die 16-Bit-Graustufen einer Tiefenkarte sind davon unabhängig.
3. Animationen in der Reihenfolge MP4, GIF, AVIF, PNG-Bildfolge.
4. Im Hauptfenster folgen auf Eingabe und Ordnerwahl die Verarbeitung und Modellwahl, Bildgestaltung und Korrekturen, Ausgabe, Presets und Programmeinstellungen, Start und Fortschritt. Bereits zusammengehörige Bediengruppen und geschützte Statusbereiche erhalten. Eine einzelne Formatwahl bleibt direkt erreichbar. Mehrere zusammengehörige Ausgaben unter „Ausgabeoptionen …“ bündeln.
5. Unten links „Standardeinstellungen“, rechts „Abbrechen“ und „Übernehmen“. Die Rückkehr zum Standard wird erst nach Übernahme wirksam. Für das Verwerfen im Dialog gilt der neutrale Dialogstil. Einen laufenden Vorgang abzubrechen ist eine rote Aktion.

Beim Prüfen Laden und Speichern alter Presets, Standardwerte, die echte Reihenfolge in beiden Sprachen und die kodierten Dateien berücksichtigen. Keine zweite Fokuslinie zeichnen. Beim Tastaturfokus auf einem Button ersetzt eine gestrichelte 1-px-Linie den normalen Rand. Bei einem geöffneten Auswahlmenü ist das Tastaturziel die Zeile in der Liste.

### Abstände und Dialogposition

| Abstand bei 100 % | Verwendung | Konstante |
| --- | --- | --- |
| 4 px | Beschriftung über dem Feld oder eng verbundene Elemente | `GAP_LABEL` |
| 8 px | Benachbarte Aktionen und Zeilen derselben Gruppe | `GAP_CONTROL` |
| 12 px | Innenrand eines Bereichs oder Abstand zwischen Titel und Beschreibung | `INSET` |
| 16 px | Getrennte Funktionsgruppen | `GAP_SECTION` |

Den freien Raum zwischen sichtbaren Kanten genau einmal ansetzen. Bei beidseitigem Abstand entsprechend aufteilen. Feste Tk-Maße einmal skalieren. CustomTkinter erhält logische Maße. Die 6 px zwischen Feld und Tooltip gelten nur dort.

Bei programmeigenen Auswahlfeldern bleiben Feld, aufgeklappte Liste und hervorgehobene Zeile eckig. Die leichte Überlappung zwischen Hauptmenü und Untermenü erhalten. Die Übergänge mit Maus und Tastatur bis zum letzten Eintrag prüfen, einschließlich Öffnen nach links und nahe der Taskleiste. Die Checkbox behält ihren Radius von 2 px.

Beim Schließen nur noch ausstehende Rückrufe des Dialogs und seiner untergeordneten Bedienelemente entfernen. Das sofortige Wiederöffnen darf weder alte Aktionen auslösen noch andere Fenster oder deren Zeitgeber beeinflussen. Wiederholtes Öffnen, Verschieben, Escape und Schließen über die Titelleiste prüfen. Die Positionsspeicherung auch bei einer verspäteten Positionsmeldung berücksichtigen.

Sichtbare Fehlertexte folgen der aktiven Sprache. Die Aufforderung „Ein Einzelbild wählen.“ beziehungsweise „Select a still image.“ einzeln ausgeben. Pfade und technische Angaben unverändert lassen. Keine allgemeinen Trennregeln anhand eines Schrägstrichs einführen.

## Ausgabe, Migration und Abnahme

**Full-SBS-Fotos mit ungerader Breite.** Beim Teilen die Außenkanten beider Halbbilder beibehalten. Nach der für das Programm vorgesehenen Orientierung aus einer Breite von `2n + 1` links die ersten und rechts die letzten `n` Spalten verwenden. Nur die mittlere Spalte entfällt. Bei `2n` alle Spalten erhalten. Unter zwei Spalten ist keine Aufteilung möglich. Vor Skalierung, Farbverknüpfung und optionalem Tausch teilen. Vorschau, Einzel- und Stapelverarbeitung müssen dieselben Ausschnitte verwenden. Das Original bleibt unverändert. Mit farblich abgesetzter Mitte und unterschiedlichen Außenkanten prüfen, insbesondere 513 → 256 und 515 → 257 Pixel je Halbbild. Diese Regel gilt auch für AnaglyphBatch. Andere Layouts, Videos und zwei getrennte Halbbilder bleiben unberührt.

Für eine Ausgabe gibt es genau ein wirksames Profil. Dialog, Vorschau der Auswahl, Auftragsdaten, Einzel- und Stapelspeicherung verwenden dieselben Formatkennungen. Ein explizites Profil hat Vorrang. Ältere Einstellungen nur beim Einlesen eindeutig in das aktuelle Profil übertragen, sofern der Erhalt der Nutzerwahl vereinbart ist. Nur das aktuelle Format speichern. Keine zweite Steuerung im Export. Die festen Modellschlüssel der Bildgenerierung bleiben ohne Versionsaliase. In StereoFine führt eine frühere alleinige SBS-TIFF-Auswahl zum bisher angezeigten Profil TIFF mit 16 Bit. Ein 8-Bit-Eingang gewinnt durch die Speicherung in 16 Bit keine zusätzliche Detailinformation.

AnaglyphBatch behält beide BAT-Dateien als direkte Einstiege, Drag-and-drop, Nummern 1 bis 18, Bereiche, Mehrfachauswahl, Größen, Matrizen, Farbreihenfolge, Dateinamen und Ordner. Reihenfolge der Ausgabeformate wie bei den Anaglyphen von StereoFine. JPEG 90 in 4:4:4 bleibt Standard, danach JPEG 95 in 4:4:4, PNG mit 16 Bit und TIFF mit 16 Bit je Kanal. Verfahren 16 (CIELab) nur mit JPEG. Bei einer unzulässigen Kombination vor dem ersten Bild korrigieren lassen. Keine teilweise ausgeführte Auswahl und keine stille Reduktion. Für die Batchdateien entfallen der Python-Quellordner und eine GUI.

Je Programm alle unterstützten Ausgabeprofile im tatsächlichen Arbeitsablauf prüfen. Frische Installation, zulässige frühere Einstellungen, Übernehmen, Abbrechen, Zurücksetzen und Neustart einschließen, soweit vorhanden. Einzeldatei und Stapel, beide Sprachen, Zielpfad und Unterordner abgleichen. Dateien erneut öffnen und Kennung, Abmessungen, Kanäle, tatsächliche Bittiefe, Farbdaten, Metadaten und gegebenenfalls Chroma-Abtastung prüfen. 16-Bit-Wege mit niedrigen Bits und Referenzwerten vor und nach Filtern prüfen. Ein höher aufgelöstes Dateiformat allein belegt keine präzise Verarbeitung. Für reproduzierte Fehler den auslösenden Fall und die erwartete Wirkung dauerhaft testen.

## Bewahrte Fachregeln

- Originale, mitgelieferte Symbole, Klänge, LUTs und sonstige Ressourcen unverändert erhalten. Vorschaukopien bleiben getrennt. Keine stillen Qualitäts-, Geräte- oder Auflösungswechsel. Lokale Verarbeitung ohne Telemetrie. Downloads für Modelle und Laufzeitkomponenten nur im vereinbarten vom Nutzer bestätigten Ablauf.
- SplatTricia validiert wiederverwendbare PLY-Szenen mit JSON-Daten zu Quelle und relevanten Parametern in `_temp/`. Fertige Ausgaben bleiben davon unabhängig. Die bewusste Ersetzung gleicher Zielnamen und die optionale Ergänzung der Einstellungen im Dateinamen beibehalten. Keine versteckten Kennungen ergänzen.
- AnaChroma behält den nicht blockierenden Editor mit zwei 3×3-Matrizen, linearem Licht und Kanalpotenzen. Reglerbereiche −0,5 bis 1,5 in 0,001-Schritten und 0,625 bis 1,25 für Potenzen. Präzise Eingaben nicht pauschal runden. Strg+Links/Rechts wechselt das Vorschauverfahren. Die separate Ausgabewahl gilt für Einzelbilder und Stapel, der Fortschritt zählt Ausgaben.
- Freeda bewahrt die Ausschnitte am jeweiligen Quellordner. Die Gestaltung des Ergebnisses bleibt unabhängig von der GUI-Palette. Nachtgold verwendet #111111 und #C6A95E. Keine zusätzlichen Web- oder Druckordner. Eingaben, Zwischenstände und Ausgaben bei der Stapelsuche trennen.
- Programm- und Vorschaudialoge verwenden die native Titelleiste mit Programmsymbol. Helles und dunkles Systemdesign sowie Rückkehr aus dem Vollbild prüfen. Beschriftungen in der aktiven Sprache. Deutsche Stereo-Bezeichnungen „linkes Halbbild“ und „rechtes Halbbild“, englisch „left view“ und „right view“.

## Quellstände und unabhängiger Paketbau

Die einzige gemeinsame Norm liegt versioniert in `docs/standards/`. Lokale Projektbeschreibungen halten Abweichungen und Nachweise fest. Überholte Normen, Anweisungen oder Paketlisten bleiben über ihre Git-Stände nachvollziehbar. Historische Veröffentlichungen, Tags und Wartungsstände unverändert erhalten. Pro gebautem Paket den genauen Quell-Commit, Plattform, Version, Norm, Abhängigkeitsstände, Dateinamen, SHA-256 und Prüfnachweis zuordnen. Ein Tag allein belegt bei später erneuerten Dateien keine Paketidentität.

Anwendungscode und Quellbeigaben ausschließlich aus dem geprüften Stand in einem leeren Baubereich zusammenstellen. Benötigte Laufzeitkomponenten eindeutig nach Version und Prüfsumme festlegen. Fehlt die passende Grundlage, den Bau abbrechen. Keine stillschweigende Übernahme nachträglich ersetzter Dateien. Historische Anwendungen nur für getrennte Vergleiche verwenden. Pakete neu entpacken, Quellkopie mit den tatsächlich erforderlichen Projektdateien abgleichen und enthaltene Prüfungen unabhängig vom Checkout ausführen. Logiktests, Paketprüfungen, reale Geräteversuche und noch offene Plattformen getrennt ausweisen.
