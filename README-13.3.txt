RECIPE CARD STUDIO 13.3 — CATALOGUE RECOVERY
Created by Brian Phillips — Create. Share. Preserve.

The supplied source collection already contains 55 unique recipes in js/sample.js.
There are 24 illustrated samples and 31 recipes with editable photo placeholders.
The cause of the live site's 24-recipe count is not confirmed. This update targets
stale application files, cache versioning, visibility of the total and picture
thumbnail fallback. It does not add another 31 recipes or claim new food photos.

INSTALL
1. Back up your existing repository and save any open card as a REC file.
2. Extract this ZIP directly into C:\Users\Atdtu\source\repos\RecipeCard.
   Replace existing files. Keep .git, existing HTML, CSS and other modules.
3. Open PowerShell in that folder and run:
   powershell -NoProfile -ExecutionPolicy Bypass -File .\Install-13.3.ps1
   This updates existing HTML asset versions and checks required shell files.
   Stop if it reports missing files. Do not publish an incomplete application.
4. Optional: node tests/test_catalogue_v133.cjs
5. Commit and push. After GitHub Pages finishes deploying, open
   refresh-catalogue.html at the same site root. Save your project first,
   close other Studio tabs and click Refresh application files.
   It removes only Studio application cache entries and its worker registration,
   not IndexedDB or localStorage. The gallery should show 55 total recipes,
   with pages of 18, 18, 18 and 1. All categories should be selected.
6. About should report 13.3. The quick sample menu should list 55 recipes.

No database, server or secret required. No files need to be manually deleted.

VERIFICATION
Node syntax checks passed for all changed JS. Catalogue test passed for 55 unique
entries, required metadata, 31 placeholders, 24 illustrated entries, pagination
arithmetic and new worker cache version. This is a targeted patch for an existing
13.2 installation, not a full standalone build. HTML, CSS and manifest were not
included in the uploaded collection; actual browser, PowerShell, PWA activation,
physical printing and GitHub deployment have not been tested end to end.
