param([string]$OutputPath = (Join-Path $PSScriptRoot 'Textures\SDCard_Label.png'))

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$textureDirectory = Split-Path -Parent $OutputPath
[System.IO.Directory]::CreateDirectory($textureDirectory) | Out-Null
$bitmap = New-Object System.Drawing.Bitmap(1024, 1280)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$cream = [System.Drawing.Color]::FromArgb(250, 248, 232)
$ink = [System.Drawing.Color]::FromArgb(34, 48, 42)
$green = [System.Drawing.Color]::FromArgb(89, 171, 84)
$lime = [System.Drawing.Color]::FromArgb(166, 205, 95)

function Fill-Rectangle($color, [single]$x, [single]$y, [single]$w, [single]$h) {
    $brush = New-Object System.Drawing.SolidBrush($color)
    $graphics.FillRectangle($brush, $x, $y, $w, $h)
    $brush.Dispose()
}

function Draw-LabelText([string]$text, [single]$size, [single]$x, [single]$y, $color, [bool]$bold = $false) {
    $style = [System.Drawing.FontStyle]::Regular
    if ($bold) { $style = [System.Drawing.FontStyle]::Bold }
    $font = New-Object System.Drawing.Font('Bahnschrift', $size, $style, [System.Drawing.GraphicsUnit]::Pixel)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $graphics.DrawString($text, $font, $brush, $x, $y, [System.Drawing.StringFormat]::GenericTypographic)
    $brush.Dispose()
    $font.Dispose()
}

$graphics.Clear($green)
Fill-Rectangle $cream 0 0 1024 248
Fill-Rectangle $lime 868 248 156 1032
Draw-LabelText 'MEMO' 150 64 42 $ink $true
Draw-LabelText 'MEMORY CARD' 36 69 198 $ink
Draw-LabelText '64' 354 70 348 $cream $true
Draw-LabelText 'GB' 87 566 581 $cream $true
Draw-LabelText 'SD' 105 82 810 $ink $true
Draw-LabelText 'CLASS 10' 42 297 844 $ink $true
$rule = New-Object System.Drawing.Pen($cream, 5)
$graphics.DrawLine($rule, [single]82, [single]773, [single]783, [single]773)
$rule.Dispose()
Fill-Rectangle $cream 75 1025 710 126
Draw-LabelText 'HIGH SPEED' 65 105 1057 $ink $true
Draw-LabelText 'EVERYDAY STORAGE' 29 82 1194 $cream
$bitmap.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose()
$bitmap.Dispose()
Write-Output "Created $OutputPath"
