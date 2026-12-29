# SplatTricia 1.2 · Entwicklungsstand

Maßgeblich ist der [gemeinsame Gestaltungs- und Bedienstandard 0.7](https://github.com/muelli1975/StereoFine/blob/e38d26b98383f7e674fb3f55a7cd37105c1193f2/docs/Gestaltungs-und-Bedienstandard_0.7.md). Die Fassung mit Ergänzung vom 29. Dezember 2026 regelt Schriften, Programmtitel und Untertitel. Die Version steht im Hauptfenster nur in der Systemtitelleiste im Format „Programmname – Version“.

## Besonderheiten und Prüffälle

Bei geringer Höhe scrollen nur die drei Spalten. Status und Aktionen bleiben am unteren Fensterrand erreichbar. Im Wiggle-Dialog bleibt Abbrechen neutral.

## Wartung

Die lokalen Module [ui_standard.py](src/splattricia/ui_standard.py), [ui_ctk.py](src/splattricia/ui_ctk.py) ermöglichen den Offline-Betrieb. [Die gemeinsamen Tests](tests/test_ui_standard.py) prüfen den festgelegten Quellstand und die Interaktion mit Tk. Für die grafischen Tests wird eine aktive Anzeige benötigt.

Änderungen an den gemeinsamen Regeln zuerst in der zentralen Referenz dokumentieren. Bei einer Übernahme die Module mit dem gemeinsamen Stand vergleichen, Prüfsummen abgleichen und die Bedienung am jeweiligen Programm prüfen.

## Abnahme vor einer Veröffentlichung

Abschnitt 9 der Referenz gilt auch für diese Fassung. Am fertigen Paket den ersten sichtbaren Fensteraufbau und wiederholt geöffnete Dialoge prüfen. Auf Deutsch und Englisch die längste mitgelieferte Auswahl geöffnet und geschlossen messen. Mit Full HD bei 100 %, 125 % und 150 % beginnen. Maus, Tab in beiden Richtungen, Eingabetasten, laufende Aufträge und Abbruch prüfen. Die automatisierten Quelltests decken nur einen Teil dieser Abnahme ab.
