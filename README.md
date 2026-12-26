# liam

A website about how amazing Liam is.

This is a static site with no build step and no runtime dependencies:

- `index.html`, `styles.css`, `main.js`: the page. It has an animated starfield, confetti, a typing tagline, count-up "amazingness metrics", a list of reasons and a certificate.
- `blender/make_assets.py`: a Blender script that builds the 3D assets from scratch (a gold extruded "LIAM" logo, a crown with glowing gems, and sparkles). It writes `assets/hero.png`, `assets/liam.glb` and `assets/liam.blend`.
- `assets/crown.svg`: a hand-written SVG fallback that the page shows until `hero.png` has been rendered.
- `.github/workflows/pages.yml`: a GitHub Actions workflow that runs the tests and deploys to GitHub Pages.

## Run it locally

Open `index.html` in a browser, or serve the folder:

```sh
npm start            # serves on http://localhost:8080 (uses npx http-server)
# or: python -m http.server 8080
```

## Generate the Blender assets

Install Blender 4.x and put `blender` on your PATH, then from the repo root:

```sh
npm run assets
# = blender --background --factory-startup --python blender/make_assets.py
```

Commit the generated `assets/hero.png`. The page picks it up automatically.

## Tests

```sh
npm test             # Node 18+, uses the built-in node:test runner
```

## Publishing

The site is meant for GitHub Pages at its default address, https://kennylowe.github.io/liam/. There is no custom domain.
