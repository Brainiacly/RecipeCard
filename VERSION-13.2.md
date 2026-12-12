# Recipe Card Studio 13.2 — Catalogue & Templates

Install over 13.1 by extracting this update into the repository root. These are new/changed files only. Keep `.git` and all earlier assets and modules. If a service-worker update is pending, use Menu > Apply available update after saving a REC backup.

## Changes
- 55 complete editable recipes (24 existing, 31 new); all have zero-inset, independently adjustable page borders. Added editable decorative dividers, including in available space under shorter text columns.
- Catalogue search includes ingredients; page size 18 keeps preview memory bounded. Counts use the filtered source data, not a fixed total.
- Blank templates, full sample, layout reuse and formatting-only reuse. Layout and formatting reuse preserve the existing recipe content, pictures, unrelated objects and reverse-side data. Layout reuse can move objects; review the result for long text or overlapping custom objects. Undo is available. Locked objects are not restyled or moved. Blank templates deliberately replace the current card only after confirmation.
- The 31 additional recipes use a clearly labeled editable photo placeholder, not misleading photographs of another dish. The 24 existing food photographs remain reusable. Browse the picture library or upload a photo; choose whether to add a new picture or replace the recipe/selected picture. Personal images stay in the local draft and are embedded by REC2 saving. The new recipes are editorial sample recipes, not independently kitchen-tested. The requested 'bunhi wrap' is interpreted as a Bánh Mì-inspired wrap.
- Equal sidebar heading alignment; no extra top spacer; organized categories, horizontal separators and compact quick access. Both sides still collapse independently. The left-side sample dropdown is under Quick sample. Reference notes and recipe utilities are available on the left; draw, design checks and command search on the right.
- IndexedDB autosave coalesces input before serializing the draft; fallback localStorage is retained. REC2 container format is unchanged.
- Version 13.2 resource references and service-worker cache updated together. No database server required.

## Cleanup after installing
Only `catalogue/index.json` is confirmed redundant. It duplicates the old 24-recipe JS data, and no current runtime source references it. Remove that exact file after extraction (the ZIP itself does not delete files). `js/sample.js` is the single authoritative catalogue. Retain `assets/photo0.jpg` and `assets/photo1.jpg`: they are still cached and older projects may refer to them. Keep the remaining JS, CSS, HTML, manifest and asset files. Generated `tests/desktop-preview.png`, `tests/mobile-preview.png`, and `tests/preview.png` are optional development screenshots and can be removed if you do not need them; test scripts are not obsolete merely because they have old version names. Historical test scripts can contain older count expectations and should not be treated as the current release suite.

The supplied file collector omitted HTML, CSS, SVG, WebP and web manifests. `tools/collect_fe_files.ps1` is a replacement that includes them and writes the dump outside the repository by default. Review the dump for sensitive information before sharing. PowerShell was not available to execute this script in the test environment.

## Verification
Assembled prior release archives and compared the JavaScript, JSON, binary JPEG/PNG files and other collected files against the user's project dump. All assembled files in the dump matched except three test screenshots that were copied from the dump. HTML/CSS and other omitted file types were recovered from the previous update packages, not directly from the live checkout.

Passed repeatedly: 55 sample canvas layouts (no measured overflow, object overlap or off-card object rectangles in the tested 5 x 7 designs), zero border insets, blank-template and format/layout preservation functions, responsive body width at 1440/768/390/320 px, picture filtering/insertion, PNG upload, embedded personal images on both REC sides, blob embedding, actual REC download and re-open, PDF page dimensions, PNG 300 DPI metadata, fallback draft storage, gallery count/search/pagination/reuse links, no uncaught JavaScript errors in the targeted integration test. Passed REC2 single-bit correction, double-bit rejection, CRC and legacy compatibility. Passed 37 JavaScript syntax checks and 49 service-worker resource path checks; all 55 catalogue image/thumbnail paths exist. The tests used an inlined Chromium document with embedded real image bytes because local HTTP navigation was blocked. Live GitHub deployment, service-worker installation/offline use, IndexedDB persistence across actual refreshes, other browsers, physical printing and the entire historical test suite remain unverified. No claim of exhaustive line-by-line behavioral verification is made.

Run current regression tests (requires Chromium, Python Playwright, Pillow, PyMuPDF and Node):

    node tests/test_rec2.cjs
    python tests/test_v132.py

The Chromium executable path in the test is the Linux testing environment's `/usr/bin/chromium`; adjust for your own machine if needed.
