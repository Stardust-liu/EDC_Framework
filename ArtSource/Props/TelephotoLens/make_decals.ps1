param([string]$OutputPath = (Join-Path $PSScriptRoot 'Textures\Lens_Markings.png'))
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
[System.IO.Directory]::CreateDirectory((Split-Path -Parent $OutputPath)) | Out-Null
$bmp = New-Object System.Drawing.Bitmap(2048, 1024)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$cream = [System.Drawing.Color]::FromArgb(238, 236, 222)
$ink = [System.Drawing.Color]::FromArgb(39, 49, 45)
$green = [System.Drawing.Color]::FromArgb(89, 171, 84)
$g.Clear($cream)

function Draw-Text([string]$text, [single]$size, [single]$cx, [single]$y, [single]$squeeze = 1.0) {
    $font = New-Object System.Drawing.Font('Bahnschrift', $size, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
    $brush = New-Object System.Drawing.SolidBrush($ink)
    $format = [System.Drawing.StringFormat]::GenericTypographic
    $width = $g.MeasureString($text, $font, 4096, $format).Width
    $state = $g.Save()
    $g.TranslateTransform($cx, $y)
    $g.ScaleTransform($squeeze, 1.0)
    $g.DrawString($text, $font, $brush, -$width / 2, 0, $format)
    $g.Restore($state)
    $brush.Dispose()
    $font.Dispose()
}

$pen = New-Object System.Drawing.Pen($ink, 3)
$focals = @(70,80,90,100,110,120,130,135,140,150,160,170,180,190,200)
foreach ($focal in $focals) {
    $angle = -90.0 + 100.0 * ($focal - 70.0) / 130.0
    if ($angle -lt 0) { $angle += 360.0 }
    $x = [single]($angle / 360.0 * 2048.0)
    $major = $focal -in @(70,100,135,200)
    $start = [single]116
    if ($major) { $start = 100 }
    $g.DrawLine($pen, $x, $start, $x, [single]127)
    if ($major) { Draw-Text ([string]$focal) 74 $x 18 0.40 }
}
$pen.Dispose()

# Generic technical markings only: no manufacturer, product-family or trademark text.
Draw-Text 'ZOOM' 148 384 365
Draw-Text '70-200 mm' 86 384 560
Draw-Text 'f/4' 98 384 694
$line = New-Object System.Drawing.Pen($green, 12)
$g.DrawLine($line, [single]240, [single]856, [single]528, [single]856)
$line.Dispose()
$bmp.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output "Created $OutputPath"
