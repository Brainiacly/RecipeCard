param(
    [string]$Root = (Get-Location).Path,
    [string]$Output = ""
)
$ErrorActionPreference = 'Stop'
$rootPath = (Resolve-Path -LiteralPath $Root).Path.TrimEnd('\','/')
if (-not $Output) { $Output = Join-Path (Split-Path $rootPath -Parent) ((Split-Path $rootPath -Leaf) + '-contents.txt') }
$outputPath = [System.IO.Path]::GetFullPath($Output)
$text = @('.html','.htm','.css','.js','.mjs','.cjs','.json','.webmanifest','.svg','.md','.txt','.py','.ps1','.ts','.tsx','.sql','.yml','.yaml','.bat','.cmd')
$binary = @('.png','.jpg','.jpeg','.webp','.gif','.ico','.avif','.woff','.woff2','.ttf','.otf','.wasm')
$excluded = @('.git','node_modules','node','dist','build','coverage','.vscode','.idea','.next','.nuxt','.vite','out','tmp','env','.venv','venv','__pycache__')
$special = @('.gitignore','.nojekyll','LICENSE','README')
function Get-ProjectFiles([string]$Directory) {
    foreach ($entry in Get-ChildItem -LiteralPath $Directory -Force) {
        if ($entry.Attributes -band [System.IO.FileAttributes]::ReparsePoint) { continue }
        if ($entry.PSIsContainer) {
            if ($excluded -notcontains $entry.Name) { Get-ProjectFiles $entry.FullName }
            continue
        }
        if ($entry.FullName -eq $outputPath -or $entry.Name -match '^(\.env(?:\.|$)|contents(?:\(|\.|$)|.*-contents\.txt$|.*secret.*|.*credential.*)') { continue }
        if (($text -contains $entry.Extension) -or ($binary -contains $entry.Extension) -or ($special -contains $entry.Name)) { $entry }
    }
}
$files = @(Get-ProjectFiles $rootPath | Sort-Object FullName)
$parent = Split-Path $outputPath -Parent
if (-not (Test-Path -LiteralPath $parent -PathType Container)) { throw "Output directory does not exist: $parent" }
$writer = New-Object System.IO.StreamWriter($outputPath,$false,(New-Object System.Text.UTF8Encoding($false)))
try {
    foreach ($file in $files) {
        $writer.WriteLine('========================================')
        $writer.WriteLine("FILE PATH: $($file.FullName)")
        $writer.WriteLine("FILENAME: $($file.Name)")
        $writer.WriteLine("SIZE_BYTES: $($file.Length)")
        $writer.WriteLine("EXTENSION: $($file.Extension.ToLowerInvariant())")
        $writer.WriteLine('----------------------------------------')
        if ($binary -contains $file.Extension) {
            $writer.WriteLine('[BINARY FILE - BASE64 ENCODED]')
            $writer.WriteLine([Convert]::ToBase64String([System.IO.File]::ReadAllBytes($file.FullName)))
        } else { $writer.WriteLine([System.IO.File]::ReadAllText($file.FullName)) }
        $writer.WriteLine(); $writer.WriteLine()
    }
} finally { $writer.Dispose() }
Write-Host "Collected $($files.Count) files into $outputPath"
Write-Host 'Review the dump for sensitive information before sharing it.'
