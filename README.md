# Recipe Card Studio — V8 update

Apply over V7, preserving all unchanged files. No backend required. Open index.html or use GitHub Pages.

The recipe builder stays on the left. A contextual text toolbar is above the workspace; a narrow right rail opens floating design panels. On small screens the rail becomes horizontal. Double-click a text object to edit it in place; Ctrl+Enter or Escape closes the editor. Fit text box adjusts the selected text object to its content. Save As downloads PDF (300 DPI raster image at the chosen paper dimensions), JPG or PNG.

The first V8 launch replaces earlier browser autosaves, as a precaution against private sample content. Subsequent V8 drafts are retained. This does not erase old Git commits, separate saved files or other browser caches.

Default sample: Crispy Carnitas Burritos, original burrito assembly using prepared carnitas; inspiration and source: Rick Bayless, Home-Style Pork Carnitas (https://www.rickbayless.com/recipe/home-style-pork-carnitas/). The food-only image is reused from the earlier generated artwork and is illustrative, not an actual photograph of this recipe. Other V7 sample recipes retain their attributions and illustrations.

Test: python tests/test_v8.py (requires Playwright and Chromium at /usr/bin/chromium). The test checks default sample, stable field focus, decimal font size, non-reflowing design drawer, PDF bytes and three viewport widths. It inlines resources because file navigation is blocked in the test environment. Not a full regression suite.
