# SplatTricia 1.2 · Entwicklungsstand

[Programmordner, Dokumentation und Prüfablauf](docs/standards/Gestaltungs-und-Bedienstandard_0.10.md#programmordner-und-projektstruktur)

Maßgeblich ist der [gemeinsame Gestaltungs- und Bedienstandard 0.10](docs/standards/Gestaltungs-und-Bedienstandard_0.10.md). Fassung 0.10 ergänzt gemeinsame Feldmaße, Checkboxen mit 2 px Radius, den neutralen Tooltip-Rahmen sowie Prüfungen für Abbruch, Menüs und Skalierungswechsel. Die Norm beschreibt das Ziel. Die folgenden lokalen Angaben dokumentieren den jeweiligen Umsetzungsstand. Die Kopfregel ordnet den Untertitel im breiten Kopf rechts neben dem Namen an, in schmalen Seitenleisten darunter. Die Regeln für Farben und Mausrad aus Fassung 0.8 gelten weiter. Vorhandene Scrollleistenpfeile sind hellgold, gesperrte Pfeile und Griffe bleiben grau. Schieberegler und Trennlinien bleiben unverändert. Die Version steht im Hauptfenster nur in der Systemtitelleiste im Format „Programmname – Version“.

## Ergänzung zu 0.10 · Abstände, Menüs und Ausgabeoptionen

Diese Regeln beschreiben die angestrebte Bedienung. Der Nachweis erfolgt je Programm und Paket.

### Verbindliche Reihenfolge der Ausgabeoptionen

Für alle elf Programme gilt die folgende Reihenfolge innerhalb der jeweiligen Auswahl. Funktionen ohne Unterstützung im aktuellen Programm oder Modus entfallen. Die Reihenfolge gilt auch für Zusammenfassungen, Dateinamenzusätze und die Tastaturnavigation. Eine Änderung der Listenposition darf weder Voreinstellungen noch gespeicherte Werte oder die Zuordnung zum Encoder ändern.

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

Für programmeigene „Ausgabeoptionen …“ gilt pro Dialog und Programmlauf die folgende Platzierung.

1. Vor dem ersten Einblenden die endgültige Größe bestimmen und den Dialog über dem aufrufenden Fenster zentrieren. Die nutzbare Arbeitsfläche beachten.
2. Nach dem Verschieben bei erneutem Öffnen die letzte gültige Position verwenden. Dies gilt auch nach Abbrechen oder Escape. Geänderte Optionen werden erst mit „Übernehmen“ wirksam.
3. Fehlt der Bildschirm oder passt das Fenster bei geänderter Skalierung nicht mehr, über dem aufrufenden Fenster neu zentrieren. Bildschirme mit negativem Ursprung gelten als gültig. Titelleiste und Aktionen müssen erreichbar bleiben.
4. Beim Programmende die Position verwerfen. Nach dem Neustart wieder zentrieren. Native Dateidialoge folgen weiterhin dem Betriebssystem.

Bei der Abnahme beide Sprachen, 100, 125 und 150 %, erneutes Öffnen, Neustart sowie zwei unterschiedlich skalierte Bildschirme prüfen. Automatische Prüfungen und noch ausstehende Praxisprüfungen getrennt ausweisen.

## Geltungsbereich und Nachweise

- Die [lokale Normfassung 0.10](docs/standards/Gestaltungs-und-Bedienstandard_0.10.md) entspricht dem [festen Stand in StereoFine](https://github.com/muelli1975/StereoFine/blob/7440e72d5be1f5c4ff5cdbd406e187cead61eb50/docs/standards/Gestaltungs-und-Bedienstandard_0.10.md). Die Git-Dateikennung lautet `a567a154e41fd0c32b6a2f5384bbf6a76046e8f6`. Der Abgleich funktioniert ohne Netzwerk.
- Die Konstante `STANDARD` in [`ui_standard.py`](src/splattricia/ui_standard.py) nennt die Fassung des gemeinsamen Tk-Bausteins. Für Kopfzeilen und das Anwendungsfenster ist der jeweilige Aufrufer zuständig.
- Der lokale CustomTkinter-Adapter in [`src/splattricia/ui_ctk.py`](src/splattricia/ui_ctk.py) setzt die Interaktion für zusammengesetzte Felder um. Die lokale Prüfsumme in `tests/test_ui_standard.py` erfasst seine programmspezifische Fassung.
- Die Windows-Messung 0.5 prüft in der Messfassung zusätzliche interne Zustände. Die reguläre Fassung wird von außen auf Fensterstart, Bedienung und Schließen geprüft. Maßgeblich sind die tatsächlich ausgeführten Fälle mit Archivprüfsumme. Eine bestandene Quellprüfung lässt noch keine Aussage über den Paketstart zu.
- `python tests/test_ui_actions.py` prüft Normkopie, Baustein, Pflichtaktionen und Gegenproben. Bei einer neuen Fassung Referenz, lokale Kopie und Prüfwerte gemeinsam aktualisieren. Vor dem Austausch die unten aufgeführten Besonderheiten am Programm nachprüfen.

## Besonderheiten und Prüffälle

Bei geringer Höhe scrollen nur die drei Spalten. Status und Aktionen bleiben am unteren Fensterrand erreichbar. Im Wiggle-Dialog bleibt Abbrechen neutral.

## Zuständigkeiten bei der Bedienung

Die Maße sind logische Pixel vor der Skalierung. Die Anwendung steuert den Auftrag und sperrt die jeweils unzulässige Aktion. Der Adapter in `ui_ctk.py` zeichnet die Zustände anhand von `ui_standard.colors`. Die Tastaturbindung `Standard04Keys` liegt vor den Klassenbindungen. Beim Halten einer Taste darf keine zweite Aktion entstehen.

| Steuerelement in `gui.py` | Aktion und Maße | Sperre und Ausnahme |
| --- | --- | --- |
| `start_button` | `start_processing` mit Rolle `start`, 130 × 42 | Während der Verarbeitung gesperrt |
| `cancel_button` | `cancel_processing` mit Rolle `danger`, 130 × 42 | Nur bei laufendem Auftrag aktiv. Nach dem Abbruchsignal gesperrt |
| Temporäre Dateien löschen | `clear_temp_files` mit Rolle `danger` | Eigene Bestätigung. Schließen des Dialogs erhält die Dateien |
| Mehrfachauswahl | 24 × 24 für das Kästchen, Beschriftung ebenfalls anklickbar | Leertaste schaltet den Wert. Tab und Umschalt+Tab überspringen unsichtbare und gesperrte Steuerelemente |
| Dialogschaltflächen | Der Dialog bestimmt Text, Breite und den eigenen Rückgabewert | Ein lokaler Abbruch beendet nur den Dialog |

Für Aktionsbuttons Leertaste, Eingabe und Eingabe am Nummernblock prüfen. Eine gesperrte Schaltfläche darf weder auf Klick noch auf Tastendruck reagieren. Bei kleiner Höhe muss die Tastaturnavigation das gewählte Feld in den sichtbaren Bereich der jeweiligen Spalte holen. Die Aktionszeile bleibt stehen.

Die Nachprüfung mit `[existing-zip] [startup-test] LAUFNUMMER SHA256` verwendet ausschließlich das angegebene Archiv für die beiden Skalierungsreihenfolgen. Der Zusatz `[existing-zip]` verhindert einen parallelen Neubau.

Die reguläre Windows-Prüfung mit `[startup-test]` testet außerdem den Abbruch beim Laden, das Öffnen und Schließen des Wiggle-Dialogs und den AVIF-Export. Die Prüfung der Modellberechnung auf einer CUDA-Grafikkarte bleibt separat.

Für den Paketvergleich `[inventory-test]` mit der Laufnummer und dem SHA-256-Wert der regulären Windows-ZIP verwenden. Referenz ist das in der Prüfdatei festgelegte Archiv der 1.1. Die Laufzeitbasis hat eine eigene Version. Bei abgelaufenem Testarchiv ist ein neuer Lauf mit neuer Kennung nötig.

## Prüfung der Dialoge und Pakete

Vor dem Einblenden müssen Dialogtasten dieselben Maße anfordern wie im sichtbaren Fenster. Die Tasten der Hauptanwendung verwenden die gemeinsame Tastatursteuerung. Eigenständig geöffnete Dialoge behalten die lokale Steuerung. Im Wiggle-Dialog zählt die gezeichnete Kontur der Taste. Die Stilangabe für die alte Rahmenfarbe reicht als Nachweis nicht aus.

Für den Vergleich der Reaktionszeiten und des Speicherbedarfs unter Windows gilt `[response-test] LAUFNUMMER SHA256`. Die Prüfsumme gehört zur ZIP-Datei der regulären Fassung. Die Prüfung vergleicht die beiden Programme auf demselben Desktop.

Beim erneuten Öffnen eines Dialogs darf eine weitere Taste den bereits eingerichteten Stil im selben Tk-Thema nicht neu konfigurieren. Die Maße, die Schriften und die sichtbaren Zustände müssen sich mit denen der ersten Taste decken.

## Wartung

Die lokalen Module [ui_standard.py](src/splattricia/ui_standard.py), [ui_ctk.py](src/splattricia/ui_ctk.py) ermöglichen den Offline-Betrieb. [Die gemeinsamen Tests](tests/test_ui_standard.py) prüfen den festgelegten Quellstand und die Interaktion mit Tk. Für die grafischen Tests wird eine aktive Anzeige benötigt.

Änderungen an den gemeinsamen Regeln zuerst in der zentralen Referenz dokumentieren. Bei einer Übernahme die Module mit dem gemeinsamen Stand vergleichen, Prüfsummen abgleichen und die Bedienung am jeweiligen Programm prüfen.

## Abnahme vor einer Veröffentlichung

Abschnitt 9 der Referenz gilt auch für diese Fassung. Am fertigen Paket den ersten sichtbaren Fensteraufbau und wiederholt geöffnete Dialoge prüfen. Auf Deutsch und Englisch die längste mitgelieferte Auswahl geöffnet und geschlossen messen. Mit Full HD bei 100 %, 125 % und 150 % beginnen. Maus, Tab in beiden Richtungen, Eingabetasten, laufende Aufträge und Abbruch prüfen. Die automatisierten Quelltests decken nur einen Teil dieser Abnahme ab.

### Offener Befund zur Windows-Startposition

Windows kann ein Hauptfenster trotz passender Größe beim gestaffelten Öffnen teilweise über den Arbeitsbereich hinaus platzieren. Die Position bleibt vollständig dem Betriebssystem überlassen. Die Startprüfung protokolliert den unveränderten Rahmen und meldet Überstände. Übergröße, nicht erreichbare Titelleisten, instabile Abmessungen oder überstehende Dialoge bleiben Fehler. Nur der getrennte Bedienungstest darf sein eigenes Fenster vor den Mausklicks ohne Größenänderung in die Arbeitsfläche verschieben.
