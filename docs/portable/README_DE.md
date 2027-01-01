# SplatTricia 1.2

[English](README_EN.md)

Mit Apple SHARP aus einem Foto eine räumliche Szene rekonstruieren und als Stereobild oder Wiggle-Animation ausgeben.

## Voraussetzungen und Start

Das vollständige Paket in einen beschreibbaren Ordner entpacken. Unter Windows `SplatTricia.exe` starten. Erforderlich sind eine kompatible NVIDIA-Grafikkarte mit aktuellem Treiber und das separat bereitgestellte SHARP-Modell. Bei mehrteiligen Paketen alle Teile im selben Zielordner zusammenführen.

## Erste Schritte

1. Einzelbild oder Bildordner auswählen.
2. Ausgabe bei der Eingabe oder einen eigenen Ausgabeordner festlegen.
3. Gewünschte Deviation und Scheinfensterlage einstellen.
4. Bei Bedarf Floating-Window-Vorhänge setzen.
5. Farb- oder Graustufen-Anaglyphe wählen.
6. **Start** anklicken.

## Bedienung

### Stereo-Einstellungen

Die **Deviation** bestimmt die horizontale Tiefenausdehnung der erzeugten Stereoszene. Die **Scheinfensterlage** legt fest, wie diese Tiefe relativ zur Bildebene verteilt wird. Der zusätzliche Scheinfenster-Rückversatz steht nur bei einer Scheinfensterlage von 100 % zur Verfügung. **Floating-Window-Vorhänge** maskieren Randbereiche, ohne die Geometrie der Szene selbst zu verändern.

Automatische 2D-zu-3D-Konvertierung bleibt eine geometrische Schätzung. Für Projektion oder andere anspruchsvolle Anwendungen sollten Deviation, Scheinfensterlage und Bildränder deshalb visuell kontrolliert werden.

## Eingabe und Ausgabe

SBS in `sbs/` und optionaler Kreuzblick in `cross/` unterstützen JPEG 90 oder 95 (4:4:4), PNG und TIFF mit 8 oder 16 Bit je Kanal, AVIF und WebP. Für optionale Anaglyphen in `anaglyph/` stehen JPEG 90 oder 95 sowie PNG und TIFF mit 16 Bit zur Wahl.

Eingabe als einzelnes Foto, beispielsweise JPEG, PNG, TIFF, WebP oder AVIF. Vorhandene gleichnamige Ergebnisse können ersetzt werden. Für Varianten die Einstellungen in den Dateinamen aufnehmen oder separate Ziele verwenden.

Wiggle unterstützt MP4, animiertes AVIF, GIF und nummerierte PNG-Folgen. Für MP4, AVIF und PNG sind 720, 1080, 1440 oder 2160 Pixel als maximale Bildhöhe wählbar (Standard 1080). Kleinere Bilder werden nicht vergrößert. Die Tiefenkarte zeigt die relative Tiefe aus der mittigen Perspektive.

## Modelle und Downloads

Die separat bezogene Datei `sharp_2572gikvuh.pt` unter `models/` ablegen. Es erfolgt kein automatischer Modelldownload.

## Einstellungen und Datenablage

Die persönlichen Einstellungen stehen in `settings.json`. Wiederverwendbare PLY-Daten liegen unter `_temp/`, optionale Tiefenkarten in `depth_maps/` und Animationen in `wiggle/`. Jede PNG-Folge erhält dort einen eigenen Ordner mit der Endung `_frames`.

## Tastenkürzel

Mit Tab und Umschalt+Tab zwischen den Bedienelementen wechseln. Die Leertaste schaltet das fokussierte Kontrollkästchen um.

## Fehlerbehebung

Bei fehlender Ausgabe zuerst den Zielpfad und den freien Speicherplatz prüfen. Bei Verarbeitungsfehlern die Hinweise in `logs/splattricia_error.log` prüfen.

## Lizenzen und Quellen

Für den eigenen Programmcode und die eigene Dokumentation gilt die [MIT-Lizenz](LICENSE.txt). Für Komponenten und Modelle Dritter gelten deren jeweilige Bedingungen.

Lizenzhinweise im Ordner `licenses/`.

[Projektseite](https://github.com/muelli1975/SplatTricia)
