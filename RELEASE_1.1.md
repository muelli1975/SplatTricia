# SplatTricia 1.1

- Add wiggle animation export as MP4, looping GIF, AVIF and PNG frame sequences.
- Add optional 16-bit depth-map PNG export.
- Add full-colour cross-view JPEG export alongside SBS and anaglyphs.
- Messages and input dialogs now match the dark interface, including the title bar on Windows 11.

## Installation

Windows 10/11 and a compatible NVIDIA graphics card are required. Download all three ZIP files and extract them into the same destination, merging their `SplatTricia` folders. Start `SplatTricia.exe`.

The SHARP checkpoint is supplied separately. Obtain `sharp_2572gikvuh.pt` from [Apple's official SHARP project](https://github.com/apple-aiml-research/ml-sharp), read and accept Apple's model terms before downloading, and place the file in `SplatTricia/models`. Processing works offline after setup.

To apply the FFmpeg refresh to an up-to-date 1.1 installation, re-extract `SplatTricia_1.1_Runtime_1.zip` into the existing application folder. Keep `settings.json` and your model file when updating.
