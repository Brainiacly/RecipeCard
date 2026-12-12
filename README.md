# Recipe Card Studio — V9.1 update

Overlay these files on V8 (and retain unchanged files). Open index.html or deploy to GitHub Pages. The Design gallery link opens gallery.html; choose a design to preview its actual card, ingredients, directions and attribution. Using a gallery design requires confirmation before replacing the current draft.

24 recipe samples with generated food imagery, 105 themes and 112 border choices. The food images are illustrative, not photographs of tested results. Samples identified as studio samples have not been independently kitchen-tested; links on other samples are references, not claims that every adaptation was verified. No private family recipes or family photographs are distributed in this update.

Dark mode follows system preference initially, and the toggle is remembered across the gallery and editor. The paper and exports retain their original colors. Photos and clipart support alternative text through the photo recipe form or selected-object inspector. The canvas exposes an accessible text description; the gallery provides a readable ingredient and direction list. PDF, PNG and JPG are raster exports and do not carry the editable alternative text; the REC project does. This is not a full accessibility conformance audit.

Open and Save use .rec: REC1 magic, 4-byte little-endian UTF-8 payload length, then JSON project data in a binary envelope. Images are embedded. This is not encrypted. Autosave uses localStorage; it is browser/origin-specific and subject to storage limits. Save a REC backup for portable storage. Fit shows the whole card; Fill covers the workspace, and Fit Content scales all visible objects within the border. Sidebars are independently collapsible, equal width on desktop. Browser refresh restores the draft and saved view preferences when storage is available.

Tests: python tests/test_v9.py requires Playwright and Chromium at /usr/bin/chromium. Automated checks do not establish physical device, printer, live clipart search, recipe accuracy or full accessibility compliance.
