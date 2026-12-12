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
