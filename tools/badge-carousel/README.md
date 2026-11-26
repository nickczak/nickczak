# Tools in orbit

An 800 × 272 transparent looping animation for the profile README.

Install Pillow with WebP support and run the generator from this directory.

```sh
python3 -m pip install Pillow
python3 generate.py
cp tools-orbit.webp ../../assets/tools-orbit.webp
```

The default export runs at 50 fps with a 16-second orbit. Adjust the timing with `--seconds` and `--fps`.

The generator writes `tools-orbit.webp`, `poster.png`, and `preview.html`. Open the HTML file in a browser for a display-synced preview with pause/play and reduced-motion support. The WebP loops continuously and uses a transparent background.

Badges change size and brightness as they move through the foreground and background. The lossless WebP preserves the antialiased badge edges and lettering.
