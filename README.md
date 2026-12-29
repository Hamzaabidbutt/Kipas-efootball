# Kipas eFootball — Matchday Editorial

A lightweight, responsive static website built from the approved Design 2 and matching 200 × 70 transparent logo. English copy is original; no competitor markup, CSS, branding artwork, or APK binaries are copied.

## What is included

- Editorial homepage with Android details, modes, installation and update guidance, device compatibility, safety, troubleshooting, FAQs, and related guides.
- Dedicated `download/` page, reached by every **Download APK** CTA. It identifies the reference site's public third-party listing and its displayed 71.63 MB file size, explicitly as unverified, and links the official KONAMI game on Google Play. The binary is not mirrored or endorsed. KONAMI prohibits redistribution of modified copies.
- Searchable, category-filtered guide index and 20 individually written guide pages covering the reference site's guide topics.
- About, editorial methodology, contact/feedback, privacy and terms pages.
- Responsive layout, semantic landmarks, native accessible FAQ accordions, local-only download-readiness checklist, feedback draft export, and original optimized WebP imagery.
- 28 prebuilt static pages. No framework, paid service, analytics, ads, database or third-party runtime dependency.

## Run locally

The HTML and assets are prebuilt; serve the repository root on any static web server.

```sh
python -m http.server 8765
```

Open http://localhost:8765/ and use the site navigation. To regenerate static pages after editing the content:

```sh
python build.py
python test_site.py
node --check assets/site.js
```

For a hosted browser test, start the server above, install Playwright and Chromium (`python -m pip install playwright; python -m playwright install chromium`), then run `python tests/browser_check.py`. The test verifies the homepage-to-download route, filtering, mobile nav, FAQ, feedback export, checklist, images and rendering; screenshots go into `test-previews/`. The browser binary was unavailable in the original build environment; this test was prepared but could not be executed there.

## Before production launch

This repository is private and the site has not been deployed. Site content is a reviewed implementation draft, not a certified full Google SERP/SEO audit or a verified APK review. Provide your owned production domain and build with `SITE_URL=https://your-domain.example python build.py` to add canonical URLs, Open Graph URLs and a sitemap. Never use the reference site's domain as your canonical origin. The relative internal links work on static hosts without a custom application.

Configure a real support address or form service if you want messages to be submitted. At present the contact page provides a local draft export only; it does not assert that reports are sent. Before launch, adapt privacy/terms to the actual host, tracking and jurisdiction, and complete an editorial and device/browser review. Do not upload modified game packages without confirmed rights, publisher authorization and appropriate security review.

## Research and content notes

See [RESEARCH-QA.md](RESEARCH-QA.md). The website is independent of KONAMI and uses original illustrations, not real gameplay screenshots.
