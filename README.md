# liam

**liam.org**: a website about how amazing Liam is.

This is a static site with no build step and no runtime dependencies:

- `index.html`, `styles.css`, `main.js`: the page. It has an animated starfield, confetti, a typing tagline, count-up "amazingness metrics", a list of reasons and a certificate.
- `blender/make_assets.py`: a Blender script that builds the 3D assets from scratch (a gold extruded "LIAM" logo, a crown with glowing gems, and sparkles). It writes `assets/hero.png`, `assets/liam.glb` and `assets/liam.blend`.
- `assets/crown.svg`: a hand-written SVG fallback that the page shows until `hero.png` has been rendered.
- `CNAME` + `.github/workflows/pages.yml`: GitHub Pages hosting on `liam.org`.
- `deploy/azure-dns.ps1`: creates the Azure DNS zone and records for GitHub Pages.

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

## Deploy (manual steps, none of them done yet)

1. Create a GitHub repo, push `main`, and under **Settings → Pages** set the source to **GitHub Actions**. The workflow runs the tests and then deploys.
2. Make sure you own the `liam.org` domain. It may already be registered to someone else.
3. Run `az login`, then `./deploy/azure-dns.ps1 -GitHubUser <you> -WhatIf` to preview and run it again without `-WhatIf` to apply. Set the name servers it prints at your registrar.
4. In GitHub **Settings → Pages**, set the custom domain to `liam.org` and enable **Enforce HTTPS** once the certificate is issued.
