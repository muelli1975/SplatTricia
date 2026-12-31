# Gestaltungs- und Bedienstandard · Verbindliche Ergänzung zu 0.10

Stand 1. Januar 2027 · Für alle elf Entwicklungszweige. Diese Regeln ergänzen die [Grundfassung](Gestaltungs-und-Bedienstandard_0.10.md). Die drei Arbeitsblöcke sind Teil der Freigabeprüfung. Eine bestandene Startprüfung allein belegt keine Format- oder Gestaltungsfreigabe.

## P1 · Dateien zwischen den Programmen weitergeben

Alle Programme mit Fotoeingabe müssen JPEG 90 und 95 mit 4:4:4, PNG und TIFF mit 8 und 16 Bit je Kanal, AVIF als Einzelbild und beide WebP-Varianten lesen. Für die Stapelauswahl, direkt geöffnete Dateien, Vorschau und Verarbeitung gelten dieselben Formate. Dazu gehören die Endungen .jpeg und .tiff und deren Großschreibung. Die Fachfunktion bleibt maßgeblich. Eine Full-SBS-Anwendung benötigt zwei korrekt angeordnete Halbbilder. Ein 16-Bit-Tiefenbild ist kein Farb-Stereopaar.

- Farbmuster mit 65 536 Abstufungen in PNG und TIFF ohne Zwischenkonvertierung prüfen. StereoFine bewahrt die Originalwerte im Master, AnaChroma im hochpräzisen Rechenweg und DepthTricia für das Farbrendering bei 16-Bit-Ausgabe. Modell- und Anzeigewege dürfen eine getrennte 8-Bit-Kopie verwenden. Eine höhere Ausgabebittiefe stellt verlorene Quellwerte nicht wieder her.
- 8-Bit-Arbeitswege verwenden den ganzen Tonwertbereich und lassen das Original unverändert. RGB16 wird im 8-Bit-Decoder auf das obere Byte abgebildet. Bei 16-Bit-Graustufen vor der RGB-Umwandlung skalieren. Die Prüfungen umfassen Schwarz, Mitteltöne, Weiß, Kanalreihenfolge, Farbraum, Orientierung und Transparenz passend zur Zielaufgabe. Keine neue 32-Bit-Option.
- TIFF mit LZW aus den eigenen 8-Bit-Exporten, Deflate und unkomprimierte TIFFs getrennt prüfen. Das Öffnen der Vorschau ersetzt die Probe mit Export nicht.
- Bei Animationen zwischen Einzelbild und Bildfolge unterscheiden. Nie stillschweigend nur Bild eins übernehmen. In Videoeingaben MP4, GIF, animiertes AVIF und die nummerierten PNG-Folgen der Wiggle-Ausgabe mit definierter Bildrate prüfen. Datum und Dateisystemreihenfolge bestimmen die Bildrate nicht. Ein Durchlauf, Dauer, Bildreihenfolge, letzte Ansicht, Abbruch, erneutes Öffnen und unvollständige Folgen sind eigene Prüfungen. Bei Fotos Animationen verständlich abweisen. ISO und stereoskopische Blu-ray-Daten bleiben spezialisierten Eingaben vorbehalten.
- Für jeden neuen Stand echte Ausgabedateien wieder einlesen. Geprüfte Quellmodule, fertige Pakete und reale Geräteversuche getrennt ausweisen. Ein lesbarer Dateiname genügt nicht.

## P1 · F1-Hilfe, Schrift und Scrollleisten

Die Mindesthöhe eines Eintrags beträgt 30 logische Pixel. Bei 125 und 150 Prozent sind das rund 38 und 45 Pixel. Bei Bedarf wächst nur der betreffende Eintrag. Es gelten 4 Pixel unter der Abschnittsüberschrift, 8 Pixel zwischen benachbarten Bereichen, 12 Pixel seitlicher Innenrand und 16 Pixel zwischen Kürzel und Erklärung sowie beim Gruppenwechsel einschließlich Trennlinie. Die reguläre Schrift entspricht 13 Pixeln oder einer vergleichbaren Systemschrift.

Kürzel sind fett, hellgolden und rechtsbündig. Erklärungen beginnen linksbündig auf derselben ersten Grundlinie. Schriftaufstieg und Zeilenhöhe messen. Keine pauschale Korrektur um einen Bildpunkt. Bei voneinander unabhängigen Abschnitten bemisst sich die Kürzelspalte je Abschnitt. Kurze Hilfen benötigen beim normalen Öffnen weder Umbruch noch Scrollleiste. Zusammengehörige Tastennamen zusammenhalten.

Die Scrollleiste erst bei realem Überlauf einblenden. Bei wieder ausreichender Fläche die volle Breite freigeben. Dunkle Spur #181818, Griff #555555, bei Hover #737373, beim Ziehen #808080, gesperrt #282828. Vorhandene Pfeile sind hellgolden, gesperrt grau. Bei erzwungenem Überlauf auch die tatsächlich gezeichnete Spur, Pfeile, Mausrad, Ziehen und letzte Zeile prüfen. Bei 100, 125 und 150 Prozent auf Deutsch und Englisch öffnen, verkleinern, vergrößern und erneut öffnen.

## P2 · Überholte Gestaltung entfernen

Für Rahmen und Eingaben gelten eckige Konturen. Die Kontrollkästchen behalten durchgängig 2 Pixel Radius. Abstände und Konturen getrennt behandeln. Keine Änderungen an Schiebereglern, Bildmasken, Vorschaugeometrie oder gespeicherten Werten.

Vor einer Entfernung auch dynamische Namen, Importe, Paketlisten, Tests, Vorlagen und Übersetzungen prüfen. Tote Bezeichner und doppelte Zustandslogik entfernen. Prüfungen müssen die verwendete Implementierung erfassen. Historische Standardfassungen, notwendige Preset-Migrationen und reproduzierbare Versionsstände bleiben erhalten. Lokale Kopien für eigenständig startende Programme werden bei jeder Änderung gemeinsam verglichen.
