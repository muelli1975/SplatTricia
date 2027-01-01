# SplatTricia 1.2

[Deutsch](README_DE.md)

Reconstruct a scene from a photo with Apple SHARP and export stereo images or wiggle animations.

## Requirements and startup

Extract the entire package into a writable folder. On Windows, run `SplatTricia.exe`.A compatible NVIDIA GPU with a current driver and the separate SHARP checkpoint are required. For multipart packages extract all parts into the same folder.

## First steps

1. Select a single image or an image folder.
2. Use an output folder beside the input or select a custom output folder.
3. Set the desired deviation and stereo-window position.
4. Add floating-window curtains when required.
5. Select colour or grayscale anaglyph output.
6. Click **Start**.

## Controls

### Stereo controls

**Deviation** controls the horizontal depth range of the generated stereo scene. **Stereo-window position** determines how that depth is distributed relative to the picture plane. The additional window backshift is available only at a window position of 100%. **Floating-window curtains** mask edge areas without changing the scene geometry itself.

Automatic 2D-to-3D conversion remains a geometric estimate. For projection or other demanding uses, deviation, window placement and image edges should be checked visually.

## Input and output

SBS images in `sbs/` and optional cross-view images in `cross/` support JPEG 90 or 95 (4:4:4), 8- or 16-bit PNG and TIFF, AVIF and WebP. Optional anaglyphs in `anaglyph/` support JPEG 90 or 95 and 16-bit PNG or TIFF.

Input is a still photo such as JPEG, PNG, TIFF, WebP or AVIF. Existing results with the same name can be replaced. Include settings in file names or use separate destinations for variations.

Wiggle supports MP4, animated AVIF, GIF and numbered PNG sequences. MP4, AVIF and PNG support maximum heights of 720, 1080, 1440 or 2160 pixels (default 1080). Smaller images are not enlarged. The depth map shows relative depth from the centre view.

## Models and downloads

Place the separately obtained `sharp_2572gikvuh.pt` in `models/`. The model is not downloaded automatically.

## Settings and data

Personal settings are stored in `settings.json`. Reusable PLY data lives in `_temp/`, optional depth maps in `depth_maps/` and animations in `wiggle/`. Each PNG sequence gets its own folder ending in `_frames`.

## Keyboard shortcuts

Use Tab and Shift+Tab to move between controls. Space toggles a focused checkbox.

## Troubleshooting

If output is missing, check the destination path and free space first. For processing errors see `logs/splattricia_error.log`.

## Licenses and sources

The original program code and documentation use the [MIT license](LICENSE.txt). Third-party components and models retain their respective terms.

See `licenses/` for notices.

[Project page](https://github.com/muelli1975/SplatTricia)
