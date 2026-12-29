# Kipas eFootball — Matchday Editorial

A lightweight responsive static website, built with the selected editorial design and 200 × 70 transparent logo. All editorial photographs are licensed stock photos rather than generated illustrations. The written guides are original.

## What is included

- Editorial homepage, Android facts, modes, installation and update guidance, device compatibility, safety, troubleshooting and FAQs.
- Separate `download/` page reached from the Download APK calls to action. There is no authorized APK present, so download availability is clearly indicated. No external redirects or copied software.
- Searchable and category-filtered guide index and 20 original guide pages.
- About, editorial methodology, contact/feedback, privacy and terms pages.
- Responsive layout, semantic landmarks, FAQ accordions, local-only safety checklist and feedback draft export.
- 28 prebuilt static pages. All website navigation and image, CSS and JavaScript assets are local. No ads, analytics or third-party runtime requests.

## Run locally

Serve the repository root on any static web server:

```sh
python -m http.server 8765
```

Open http://localhost:8765/. After changing page content, rebuild and validate:

```sh
python build.py
python test_site.py
node --check assets/site.js
```

For browser smoke tests, start the local server, install Playwright and Chromium, and run `python tests/browser_check.py`. Browser execution was blocked by an unavailable Chromium binary in the build environment; the included script is ready for a compatible local or CI runner.

## Before public launch

Set the owned production domain with `SITE_URL=https://your-domain.example python build.py` for canonical URLs, Open Graph URLs and sitemap. Configure an actual support inbox or form service if needed. The present feedback form saves a local draft and does not transmit data. Review privacy/terms for the final hosting configuration, complete browser testing and perform the full content/SEO review. Add an APK only once its redistribution rights and safety are established.

See [RESEARCH-QA.md](RESEARCH-QA.md) and [PHOTO-CREDITS.md](PHOTO-CREDITS.md).
