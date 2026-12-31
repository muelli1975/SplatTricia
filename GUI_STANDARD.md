# SplatTricia 1.2 · Entwicklungsstand

Maßgeblich ist der [gemeinsame Gestaltungs- und Bedienstandard 0.10](docs/Gestaltungs-und-Bedienstandard_0.10.md). Fassung 0.10 ergänzt gemeinsame Feldmaße, Checkboxen mit 2 px Radius, den neutralen Tooltip-Rahmen sowie Prüfungen für Abbruch, Menüs und Skalierungswechsel. Die Norm beschreibt das Ziel. Die folgenden lokalen Angaben dokumentieren den jeweiligen Umsetzungsstand. Die Kopfregel ordnet den Untertitel im breiten Kopf rechts neben dem Namen an, in schmalen Seitenleisten darunter. Die Regeln für Farben und Mausrad aus Fassung 0.8 gelten weiter. Vorhandene Scrollleistenpfeile sind hellgold, gesperrte Pfeile und Griffe bleiben grau. Schieberegler und Trennlinien bleiben unverändert. Die Version steht im Hauptfenster nur in der Systemtitelleiste im Format „Programmname – Version“.

## Ergänzung zu 0.10 · Abstände, Menüs und Ausgabeoptionen

Diese Regeln beschreiben die angestrebte Bedienung. Der Nachweis erfolgt je Programm und Paket.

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

- Die [lokale Normfassung 0.10](docs/Gestaltungs-und-Bedienstandard_0.10.md) entspricht dem [festen Stand in StereoFine](https://github.com/muelli1975/StereoFine/blob/8e0d1252da6f81817bb52036827ceb2e16095954/docs/Gestaltungs-und-Bedienstandard_0.10.md). Die Git-Dateikennung lautet `90a03f633439ec91d6ef7999cd6343ceb539255e`. Der Abgleich funktioniert ohne Netzwerk.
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
