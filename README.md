# Kipas eFootball — Matchday Editorial

A lightweight responsive static website, built with the selected editorial design and 200 × 70 transparent logo. All editorial photographs are licensed stock photos rather than generated illustrations. The written guides are original.

## What is included

- Editorial homepage, Android facts, modes, installation and update guidance, device compatibility, safety, troubleshooting and FAQs.
- Separate `download/` page reached from the Download APK calls to action. The single Download APK button on that page opens the official KONAMI eFootball Google Play listing in a new tab with `rel="nofollow noopener noreferrer"`. No APK binary is copied or hosted.
- Searchable and category-filtered guide index and 20 expanded original guides, each with practical decision tables, examples, four FAQs, and its own real 768 × 401 WebP thumbnail.
- About, editorial methodology, contact/feedback, privacy and terms pages.
- Responsive layout, semantic landmarks, FAQ accordions, local-only safety checklist and feedback draft export.
- 100 independent JSON-LD script blocks across 28 pages: appropriate WebPage, WebSite, Organization, BreadcrumbList, Article, FAQPage, CollectionPage, ItemList, AboutPage and ContactPage types. No bundled @graph or speculative product/review markup. All website navigation and image, CSS and JavaScript assets are local except the one approved Google Play installation link. No ads, analytics or third-party runtime requests.

## Run locally

Serve the repository root on any static web server:

```sh
python -m http.server 8765
```

Open http://localhost:8765/. After changing page content, rebuild and validate:

```sh
python build.py
python test_site.py
python test_schemas.py
python test_content.py
node --check assets/site.js
```

For browser smoke tests, start the local server, install Playwright and Chromium, and run `python tests/browser_check.py`. Browser execution was blocked by an unavailable Chromium binary in the build environment; the included script is ready for a compatible local or CI runner.

## Before public launch

Set the owned production domain with `SITE_URL=https://your-domain.example python build.py` for canonical URLs, Open Graph URLs, absolute structured-data URLs and sitemap. The unpublished draft uses relative JSON-LD references; do not set a competitor domain. Valid structured data does not guarantee rich results. Configure an actual support inbox or form service if needed. The present feedback form saves a local draft and does not transmit data. Review privacy/terms for the final hosting configuration, complete browser testing and perform the full content/SEO review. Add an APK only once its redistribution rights and safety are established.

See [RESEARCH-QA.md](RESEARCH-QA.md) and [PHOTO-CREDITS.md](PHOTO-CREDITS.md).
