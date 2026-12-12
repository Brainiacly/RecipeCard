$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
# Run after extracting the update into the existing RecipeCard repository.
foreach ($name in @('index.html','gallery.html')) {
    if (!(Test-Path -LiteralPath $name)) { throw "Missing $name. Extract into your existing RecipeCard repository." }
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
foreach ($name in @('index.html','gallery.html')) {
    $path = Join-Path $PSScriptRoot $name
    $html = [IO.File]::ReadAllText($path)
    # Update local JS and CSS query versions; leave third-party URLs alone.
    $html = [regex]::Replace($html, '(?<asset>(?:src|href)="(?:\./)?(?:js|css)/[^"?]+)(?:\?v=[^" ]+)?"', '${asset}?v=13.3"')
    [IO.File]::WriteAllText($path,$html,$utf8)
}
$worker = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'sw.js'))
$match = [regex]::Match($worker,'const ASSETS=(\[.*?\]);')
$assets = $match.Groups[1].Value | ConvertFrom-Json
$missing = @($assets | Where-Object { $_ -ne './' -and !(Test-Path -LiteralPath ($_ -split '\?')[0]) })
if ($missing.Count) { throw ('Missing application files: ' + ($missing -join ', ')) }
$sample = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'js/sample.js'))
$recipes = [regex]::Match($sample,'const samples=(\[.*?\]);').Groups[1].Value | ConvertFrom-Json
if ($recipes.Count -ne 55) { throw "Expected 55 recipes; found $($recipes.Count)." }
Write-Host "Verified $($recipes.Count) recipes and $($assets.Count) application resource paths. Version 13.3 ready to commit." -ForegroundColor Green
