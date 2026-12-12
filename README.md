# Recipe Card Studio — V9.8 update

Created by Brian Phillips.

Overlay this update on V9.6; retain the unchanged application files and the repository's .git folder. Open index.html or deploy to GitHub Pages. The Design gallery link opens gallery.html; choosing a design requires confirmation before replacing the current draft.

## V9.8 (includes V9.7)

- Picture frames have a solid backing option and placement: inside, centered on, or outside the photograph edge. Adjust depth, inset and color independently; the preview displays the photograph and its frame. At zero inset, outside placement preserves the image pixels. On small photographs, depth and inset are bounded to keep a usable opening. Move an outside frame away from the card edge to avoid clipping at print boundaries. Material textures are digitally simulated. Oval frames have a continuous oval surround rather than rectangular ornament patterns.
- 119 border options (including no border): added brushed/polished steel, dark walnut, golden oak, whitewashed wood, carved mahogany and antique bronze. The same border catalog is available for the card and pictures. Existing IDs are unchanged for REC compatibility.
- Catalogs have alphabetized names within categories; recipes, themes, borders, layouts, paper and built-in artwork/content have category choices. Fonts have alphabetical groups by font family. Ingredients, directions and layer order remain in their meaningful sequence. Current selections remain available when filtering.
- Night mode is the initial default. Light mode uses muted, low-glare surfaces and dark text; existing explicit theme preferences are honored. Card colors and exports remain unchanged.
- About dialog and original SVG silverware peace symbol in the editor, gallery and browser tab.

## Double-sided beta

Select **Double-sided Beta** above the card preview to create a matching blank reverse. Use **Front · 1** or **Back · 2** to edit each side independently. Both sides share paper dimensions; objects, designs and layer order are independent. The reverse inherits the front's starting border and background. Turning the beta off returns to the front without deleting the reverse draft. The REC file and autosave retain both sides and the active side, including when the reverse is temporarily disabled. New Recipe or choosing a sample replaces the whole project after confirmation. Save a backup before doing so. Older single-sided REC projects still work.

PDF downloads contain one page for ordinary cards or two same-size pages in front-then-back order when double-sided mode is enabled. Select the desired side to download a JPG or PNG; the filename identifies the side. For physical duplex printing, select your printer's two-sided printing and correct flip edge; test orientation and alignment on plain paper first. Print offsets and front/back registration depend on the printer. Existing raster-export limitations apply.

The startup legacy-sample check no longer rejects the intentionally reused food-only carnitas image. Projects saved by V9.8 restore without repeating the older sample-migration filter. The application does not upload or publish locally saved recipes.

24 recipe samples with generated food imagery, 105 themes and 18 layouts remain unchanged. Food images are illustrative, not photographs of tested results. Studio samples have not been independently kitchen-tested; links on other samples are references, not claims that every adaptation was verified. No private family recipes or family photographs are distributed in this update.

Photos and clipart support alternative text through the photo recipe form or selected-object inspector. PDF, PNG and JPG are raster exports and do not carry editable alt text; REC projects do. This is not a full accessibility conformance audit.

Open and Save use .rec: REC1 magic, 4-byte little-endian UTF-8 payload length, then JSON project data in a binary envelope. Images are embedded. This is not encrypted. Autosave uses localStorage; it is browser/origin-specific and subject to storage limits. Save a REC backup for portable storage. Fit shows the whole card; Fill covers the workspace; Fit Content scales visible objects inside the border. Sidebars remain independently collapsible.

Tests: python tests/test_duplex_v98.py, python tests/test_v97.py, python tests/test_v9.py, python tests/test_object_tools_v95.py, python tests/test_clipart_v93.py require Playwright and Chromium at /usr/bin/chromium. The automated browser tests inline local resources due to restrictions on navigation in the test environment. The duplex test exercises the restoration logic using a simulated browser-storage restart and verifies two-page PDF structure. They do not establish real-origin refresh persistence, physical device, printer, live clipart search, recipe accuracy or complete accessibility compliance.

## V9.12 update (install over V9.10 or V9.11)

- Picture frames now use the selected artwork for shaped and rectangular photographs, with solid backing, placement, depth, inset, and independent frame finish/strength. Frame finish is separate from the photo surface finish. The frame preview follows the current selection.
- Arrange and right-click menus include horizontal and vertical flip for images, artwork and text; unlocked multiple selections mirror as a group. Flip flags are saved in REC and used by the print renderer.
- Paste plain text or supported image data from other apps using Ctrl/Cmd+V, or the Paste action where the browser allows clipboard reads. Editable objects copied from the studio can be pasted into the studio. Rich text is imported as plain text; inaccessible remote images may need to be downloaded and uploaded. Arbitrary application files cannot be pasted as editable content.
- Image uploads, external clipart imports and image clipboard imports require a rights acknowledgment. The REC, PDF, JPEG and PNG download actions also request a content-rights acknowledgment. These notices do not provide a legal guarantee. Browser printing through the app is gated; the browser's own interface and third-party copying are outside the application's control.
- Both panel edges feature independent plus/minus toggles. Mobile file actions, formatting and recipe tabs scroll horizontally. Night mode remains the default for new visitors, and About includes the silverware logo and creator credit.
- Automated checks: `python tests/test_v912.py`, `python tests/test_frames_v911.py`, `python tests/test_space_v911.py` (Playwright and Chromium needed for tests, not for the application). Older tests that trigger export or upload need to account for the new confirmation dialog.

## V9.13 cumulative update (install over V9.10, V9.11, or V9.12)

- **Draw**, in the fixed footer, opens a drawing workspace. Use the card itself as the reference or switch to a blank drawing board. Brush, eraser, straight line, arrow, rectangle, ellipse, and triangle support adjustable color, width, opacity, shape fill and optional 15-degree line/arrow snapping. Undo/redo works inside the drawing workspace. The in-board eyedropper samples the composite artwork and underlying card; the separate screen eyedropper is available when the browser supports the secure-context EyeDropper API. The fallback samples only the drawing workspace. Finished drawings are cropped to visible ink, embedded as transparent PNG image layers, and can be moved, resized, rotated, flipped, removed, saved and exported. Individual strokes cannot be changed after insertion. Uninserted strokes are not autosaved. Large boards are capped at 2400 pixels per dimension.
- **Font → Advanced typography · Beta** offers indentation, tracking, paragraph spacing, a drop cap with independent typeface, color, scale and gap, and a text-range formatter for mixed fonts, sizes and colors. It is available for one selected, plain, single-column text object. Line spacing remains in the main Font panel. Mixed-font runs are tied to the exact text and are invalidated when the underlying text is edited; rich paste remains plain text. The drop cap uses measured glyph dimensions; it flows alongside lines until its measured height is reached, rather than a specified line count. A cap that cannot fit alongside text at the chosen size falls back to a normal first letter. Advanced text uses one shared canvas layout for preview and export. Complex script shaping, physical printer output and every font combination are not certified. 
- Right-click includes custom left/right relative rotation and a precise absolute angle. Standard +/- 90 degree and flip actions are retained. Dialog keyboard actions are isolated from the main editor.
- Includes all V9.12 update files so V9.10 users can install this cumulative patch without applying the intervening updates. Other project files and assets are not included; retain the existing repository contents.
- Checks run: `python tests/test_v913.py` and `python tests/test_v912.py` using headless Chromium. The tests cover drawing insertion, undo/redo, eyedropper sampling, REC round-trip, layer inclusion, advanced text layout, rotation, flips, frame material, paste, consent, About and viewport controls. This is not a complete regression audit or a physical print/device test.

Additional regression tests passed: `test_frames_v911.py` (118 nonempty distinct frame renderings across eight shapes, with and without solid backing) and `test_space_v911.py` (new shapes and artwork).

## V9.14 picture border correction (install over V9.13)

- Picture properties provide **None — remove border** and **Remove picture border**, even when a category is active. Removal also clears the independent frame finish, without altering the photograph or its surface finish.
- The category selector filters the actual available border choices; None stays available as a removal command. If the current border belongs to another category, the applied frame stays unchanged until you choose another one. The picture inspector shows the applied border name.
- Page border categories are filtered as well. Changing a filter is not a design change.
- Nonrectangular picture frames use a stroked shape contour and compositing mask, rather than subtracting two differently scaled shapes. This keeps concave outlines such as stars, crescents and hearts visible and supports inside, centered and outside placement. Original rectangular artwork remains available; curved frames adapt the artwork to the shape.
- Browser regression coverage: `tests/test_frames_v914.py` and `tests/test_frames_v911.py`. The tests require Python, Playwright and Chromium; the app itself does not.

## V9.15 — Section frames, divider artwork and texture layers

- Select a text box, open Object content, then Section border. The existing categorized frame library supports inside, centered and outside placement, depth, inset, backing, finish and removal. Border padding is included in both standard and advanced text measurement.
- Open Dividers in the design toolbar (or Add content). Choose a visual thumbnail, orientation, color and stroke weight. Add the artwork or update a selected divider. The divider is an image layer, with the usual move, resize, rotate, duplicate, delete and export support. Egyptian-inspired pictograms are decorative, not a historical translation.
- Open Themes & layouts → Layered background textures. Set up to two independent texture layers, each with a category, preview, opacity and scale. Select None to remove a layer. Textures are procedural, local, repeatable and printable; no external image service is required.
- Existing REC and autosave serialization preserves the new properties. Existing cards without these properties render as before.
- Tested using Chromium: section border and removal, divider category filtering and insertion, both texture layers and all texture renderers; V9.14 frame regression test also passed. Physical printing and comprehensive mobile regression have not been tested for this update.
