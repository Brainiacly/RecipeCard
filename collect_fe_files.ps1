param(
    [string]$Output = "contents.txt",
    [string]$Root = (Get-Location).Path
)

Write-Host "========================================"
Write-Host "Target Root: $Root"
Write-Host "Target Output: $Output"
Write-Host "========================================"

# ---------------------------------------------------------
# Allowed extensions (TEXT + BINARY)
# ---------------------------------------------------------
$allowedExtensions = @(
    ".py", ".ts", ".tsx", ".js", ".json",
    ".txt", ".sql", ".ps1",

    # Binary formats
    ".png", ".jpg", ".jpeg", ".gif",
    ".ico", ".db", ".sqlite", ".mwb", ".ql"
)

# ---------------------------------------------------------
# Directory exclusions
# ---------------------------------------------------------
$excludeDirNames = @(
    "node_modules", "node",
    "dist", "build", "coverage", "docs",
    ".git", ".github", ".vscode", ".idea",
    ".next", ".nuxt", ".vite",
    "out", "tmp",
    "env", ".venv", "venv",
    "__pycache__"
)

# ---------------------------------------------------------
# File exclusions (ONLY the output file)
# ---------------------------------------------------------
$excludeFileNames = @(
    ".gitignore",
    $MyInvocation.MyCommand.Name
)

# Add only the current output file
$outName = [System.IO.Path]::GetFileName($Output)
$excludeFileNames += $outName

# ---------------------------------------------------------
# Wipe output file early
# ---------------------------------------------------------
if (Test-Path $Output) {
    Remove-Item $Output -Force -ErrorAction SilentlyContinue
}

# ---------------------------------------------------------
# File filter logic
# ---------------------------------------------------------
function Test-IsAllowedFile {
    param([System.IO.FileInfo]$File)

    if ($excludeFileNames -contains $File.Name) { return $false }

    $cleanPath = $File.FullName.Replace('/', '\')
    foreach ($dir in $excludeDirNames) {
        if ($cleanPath -match "\\$dir\\") { return $false }
    }

    $extLower = $File.Extension.ToLowerInvariant()
    if ($allowedExtensions -contains $extLower) { return $true }

    return $false
}

# ---------------------------------------------------------
# MAIN SCAN
# ---------------------------------------------------------
Write-Host "Scanning files..."
$rawFiles = Get-ChildItem -Path $Root -Recurse -File -Force
$files = $rawFiles | Where-Object { Test-IsAllowedFile $_ } | Sort-Object FullName

Write-Host "Total raw files discovered: $($rawFiles.Count)"
Write-Host "Files qualifying filter rules: $($files.Count)"

if ($files.Count -eq 0) {
    Write-Warning "No matching files found. Verify you are inside your project folder."
    return
}

# ---------------------------------------------------------
# Output writer
# ---------------------------------------------------------
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$writer = New-Object System.IO.StreamWriter($Output, $false, $utf8NoBom)

try {
    foreach ($file in $files) {
        $writer.WriteLine("========================================")
        $writer.WriteLine("FILE PATH: $($file.FullName)")
        $writer.WriteLine("FILENAME: $($file.Name)")
        $writer.WriteLine("SIZE_BYTES: $($file.Length)")
        $writer.WriteLine("EXTENSION: $($file.Extension.ToLowerInvariant())")
        $writer.WriteLine("----------------------------------------")

        try {
            $bytes = [System.IO.File]::ReadAllBytes($file.FullName)
            $ext = $file.Extension.ToLowerInvariant()

            # TEXT FILES
            if ($ext -in @(".py",".ts",".tsx",".js",".json",".txt",".sql",".ps1")) {

                # Try UTF-8
                $content = [System.Text.Encoding]::UTF8.GetString($bytes)

                # Try UTF-16 LE
                if ($content.Trim().Length -eq 0 -and $bytes.Length -ge 2 -and
                    $bytes[0] -eq 0xFF -and $bytes[1] -eq 0xFE) {
                    $content = [System.Text.Encoding]::Unicode.GetString($bytes)
                }

                # Try UTF-16 BE
                if ($content.Trim().Length -eq 0 -and $bytes.Length -ge 2 -and
                    $bytes[0] -eq 0xFE -and $bytes[1] -eq 0xFF) {
                    $content = [System.Text.Encoding]::BigEndianUnicode.GetString($bytes)
                }

                # Fallback ASCII
                if ($content.Trim().Length -eq 0) {
                    $content = [System.Text.Encoding]::ASCII.GetString($bytes)
                }

                $writer.WriteLine($content)
            }
            else {
                # BINARY FILES → Base64 encode
                $b64 = [System.Convert]::ToBase64String($bytes)
                $writer.WriteLine("[BINARY FILE - BASE64 ENCODED]")
                $writer.WriteLine($b64)
            }

            $writer.WriteLine("")
        }
        catch {
            $writer.WriteLine("[ERROR READING FILE]")
        }

        $writer.WriteLine("")
    }
}
finally {
    $writer.Close()
}

Write-Host ""
Write-Host "Done! Output saved to: $Output"
