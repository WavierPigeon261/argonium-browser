# Argonium branding assets

Place the original icon files here using these names:

- `icons/windows/Argonium.ico` — multi-size Windows application icon.
- `icons/windows/Argonium-document.ico` and `Argonium-pdf.ico` — multi-size
  Windows file-type icons retaining the document and PDF cues.
- `icons/vector/Argonium.svg` — editable vector source.
- `icons/raster/Argonium-16.png` through `Argonium-256.png` — raster exports, with the pixel size in each filename.

The build copies the application ICO to Chromium's Windows launcher, browser,
and app-list locations, and the file-type ICOs to the document/PDF locations.
The document and PDF artwork is based on Chromium 156's corresponding icons,
converted to grayscale while preserving their file-type cues. The build also
installs the SVG and PNG sizes as product-logo resources and recolors the
animated product logo to match Argonium.

The New Tab Page and first-run welcome page use the Argonium wordmark and mark.

The Poppins Bold font remains bundled locally in `fonts/Poppins-Bold.ttf`, with
its SIL Open Font License in `fonts/OFL.txt`; the build does not fetch fonts at
runtime.
