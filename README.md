# Recipe Card Studio — Web Edition

Extract the entire ZIP. Open index.html in Edge or Chrome. No server, installation, or external libraries are required. Keep the folders together. For GitHub Pages, publish the folder contents from the repository root.

## Editing
Choose Design & paper to change style, layout, borders, size and ingredients columns separately. Click objects to open their inspector; double-click text to focus its editor. Shift-click selects multiple objects; Select all selects all visible content. Drag to move, drag selection handles to resize; multi-object resizing is proportional. Borders are page-level settings, not objects. Use toolbar or keyboard Ctrl+A/C/V/X/D/Z/Y, Delete, Escape and arrow keys. Text inputs retain normal shortcuts. Add ingredients or steps in the inspector, one entry per line. Add content includes two starter pictures, decorations, photo import and a Wikimedia Commons search link. Verify licenses before importing downloaded art. Font choices depend on installed system fonts; imported fonts are available for the current session only.

Save project downloads JSON; Open restores it. Autosave uses browser localStorage when available. PNG/JPEG export uses 300 pixels per inch of selected dimensions; browser image metadata may report 96 DPI, so choose the intended physical dimensions when printing. Print / PDF invokes the browser print dialog; select actual size and the appropriate paper, or Save as PDF. Printer margins may vary. Text automatically shrinks inside its box and reports overflow if it cannot fit. Small cards and long recipes may need manual rearrangement. Single-page projects only. No nutritional facts.

## Structure
index.html — interface
css/editor.css — editor and print appearance
js/sample.js — initial family recipe and embedded starter images
js/designs.js — styles, borders, layouts, paper and font choices
js/render.js — canvas painting and text fitting
js/editor.js — editing, selection, persistence and export
assets/ — original starter pictures
tests/test_browser.py — Playwright browser smoke test (Python and Playwright needed only for testing; Chromium executable path is Linux-specific).

## Verification
Browser smoke test exercised all 18 layouts, 24 styles, 37 border choices including None, nine preset paper sizes, columns, multi-selection scaling, copy/paste/delete, undo/redo, step editing, PNG download and project save/load. The test loaded the HTML and scripts inline because direct local navigation was blocked in the test environment. Actual Windows launch, print/PDF dialog, live Wikimedia search and physical printer output were not verified. Layouts are normalized to paper dimensions, not guaranteed to fit every recipe on every size; manual adjustment may be needed. Rotation hit-testing uses unrotated bounds. No persistent group objects, automatic pagination or multi-page editing yet.
