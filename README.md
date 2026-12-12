# Recipe Card Studio — Web Edition

Extract the entire ZIP. Open index.html in Edge or Chrome. No server, installation, or external libraries are required. Keep the folders together. For GitHub Pages, publish the folder contents from the repository root.

## Editing
Choose Design & paper to change style, layout, borders, size and ingredients columns separately. Click objects to open their inspector; double-click text to focus its editor. Shift-click selects multiple objects; Select all selects all visible content. Drag to move, drag selection handles to resize; multi-object resizing is proportional. Borders are page-level settings, not objects. Use toolbar or keyboard Ctrl+A/C/V/X/D/Z/Y, Delete, Escape and arrow keys. Text inputs retain normal shortcuts. Add ingredients or steps in the inspector, one entry per line. Add content includes built-in shapes and artwork, photo import and live Wikimedia Commons search. Verify licenses before importing downloaded art. Font choices depend on installed system fonts; imported fonts are available for the current session only.

Save project downloads JSON; Open restores it. Autosave uses browser localStorage when available. PNG/JPEG export uses 300 pixels per inch of selected dimensions; browser image metadata may report 96 DPI, so choose the intended physical dimensions when printing. Print / PDF invokes the browser print dialog; select actual size and the appropriate paper, or Save as PDF. Printer margins may vary. Text automatically shrinks inside its box and reports overflow if it cannot fit. Small cards and long recipes may need manual rearrangement. Single-page projects only. No nutritional facts.

## Structure
index.html — interface
css/editor.css — editor and print appearance
js/sample.js — public recipe samples and embedded original illustrations
js/designs.js — styles, borders, layouts, paper and font choices
js/render.js — canvas painting and text fitting
js/editor.js — editing, selection, persistence and export
assets/ — original starter pictures
tests/test_browser.py — Playwright browser smoke test (Python and Playwright needed only for testing; Chromium executable path is Linux-specific).

## Verification
Browser smoke test exercised all 18 layouts, 24 styles, 37 border choices including None, nine preset paper sizes, columns, multi-selection scaling, copy/paste/delete, undo/redo, step editing, PNG download and project save/load. The test loaded the HTML and scripts inline because direct local navigation was blocked in the test environment. Actual Windows launch, print/PDF dialog, live Wikimedia search and physical printer output were not verified. Layouts are normalized to paper dimensions, not guaranteed to fit every recipe on every size; manual adjustment may be needed. Rotation hit-testing uses unrotated bounds. No persistent group objects, automatic pagination or multi-page editing yet.

## Border & toolbar update (v2)
The fixed sidebar toolbar provides Themes, Borders, Paper, Add, Content, Font, Arrange and Layers; only the active panel scrolls. Use Themes or Borders search to narrow the catalog. There are 81 themes and 97 border choices (including None), with 18 layout choices. New procedural border artwork includes metal frames, horseshoes, four-leaf clovers, filigree, seasonal and holiday designs. No external artwork is needed for these frames.

Borders → Edge inset sets the requested distance from the paper edge in inches. Frame depth sets its decorative width in inches. Line weight, opacity and color are separate. The renderer limits inset and depth to safe fractions of the shorter paper dimension; the preview reports actual effective dimensions. Metallic finishes use fixed metal gradient palettes. Borders draw beneath recipe objects; Fit content inside border scales and moves visible content as a group, and is undoable. Applying a layout also fits content inside the current frame. Border changes leave manual positions intact; use Fit content inside border if the status warns about proximity. Decorative corners and rotated objects may still need manual adjustment. Holiday themes cover many common US and international observances, not every holiday worldwide.

Verification for v2: the updated browser smoke test passed all 81 themes, 97 border choices, 18 layouts, nine preset paper sizes, inset/depth controls, fit-to-border, and existing editing and export operations. Tests do not establish print quality or every combination of dimensions, layout and border. Windows launch, external search, and physical printing remain unverified.

## V3 responsive workspace

Phone layouts put the card first and the collapsible editing panel below it. Wider screens use a side-by-side inspector. The eight design tools, scrollable quick actions, export menu, touch multi-select toggle, 44px touch controls and responsive fit mode work without a framework or backend. Manual zoom is retained until Fit is selected again. Browser tests cover six viewport sizes; physical devices and Safari have not been tested. The regression tests inline local scripts/styles because local HTTP navigation is blocked in the test environment.

## V4: automatic viewport fitting
The card opens at the largest zoom that fits both available workspace dimensions, with consistent padding and centered positioning. Automatic fitting follows screen, panel, and paper changes (including undo and new projects). Manually moving the zoom slider disables automatic fitting until Fit is selected. Resource URLs include a version query to reduce stale browser assets after deployment. Tests: `python tests/test_auto_fit.py`, `python tests/test_responsive.py`, `python tests/test_browser.py` (Chromium with Playwright). Tests inline the local source files because the test environment blocks local HTTP navigation.

## V5
Font sizes accept 1–200 canvas pixels in 0.01 increments, with two decimal places displayed. Auto fit may reduce the rendered size; disable it for exact sizing. Selection actions remain in a persistent bottom dock, and checkbox labels align horizontally.
Run `python tests/test_footer.py` for precision and footer regression checks.

## V6 recipe-first workspace
The Recipe panel is the default. Choose Title, Servings & time, Ingredients, Steps, Family story, Notes or Photo. Entries can be added, removed and reordered. Design & layout opens Themes, Borders, Paper and Add; Object tools opens Content, Font, Arrange and Layers. The card fits the available workspace with reduced padding; Hide editor enlarges the workspace. Existing saved projects remain compatible. `tests/test_builder.py` checks the new workflow in Chromium using an inline test harness. Older regression tests may require opening the secondary menus before clicking their controls.

V6 also moves the secondary menus into the top toolbar, leaving the form area scrollable. Arrange offers left/right/top/bottom alignment to the safe border and horizontal/vertical centering of the selection. Dragging within eight screen pixels of the card center snaps to the center and shows a temporary guide; hold Alt to bypass snapping. X/Y and dimensions are percentages of the card. `python tests/test_alignment.py` and `python tests/test_auto_fit.py` verify center alignment, guides and startup fitting. Tests use Chromium, not physical touch devices or printers.

## V7 update
Public sample recipes are attributed to Martha Stewart, Ina Garten and Alton Brown with source links. Illustrations are original schematic food artwork, not publisher photographs. Online search requests reusable Wikimedia Commons bitmap results and stores source/license metadata with imported objects; check attribution and licensing before publishing. Theme and border menus are categorized and alphabetized. Old default recipe autosaves matching the former title are replaced; other locally saved projects may remain. Replace both old photo assets, and review your Git history and old project files separately.
