# Génère assets/icon.ico (multi-résolutions) et assets/icon.png (logo 256 px).
# Utilisé avant PyInstaller par build_windows.bat et par GitHub Actions.
param(
    [string]$OutputDir = (Join-Path (Split-Path -Parent $PSScriptRoot) "assets")
)

Add-Type -AssemblyName System.Drawing
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

function New-IconPng {
    param([int]$Size)

    $bitmap = New-Object System.Drawing.Bitmap($Size, $Size, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $graphics.Clear([System.Drawing.Color]::Transparent)

    # Fond arrondi sombre
    $max = [float]($Size - 1)
    $diameter = [float]($Size * 0.44)
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $path.AddArc([float]0, [float]0, $diameter, $diameter, 180, 90)
    $path.AddArc([float]($max - $diameter), [float]0, $diameter, $diameter, 270, 90)
    $path.AddArc([float]($max - $diameter), [float]($max - $diameter), $diameter, $diameter, 0, 90)
    $path.AddArc([float]0, [float]($max - $diameter), $diameter, $diameter, 90, 90)
    $path.CloseFigure()

    $background = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 11, 18, 32))
    $graphics.FillPath($background, $path)
    $borderWidth = [float][Math]::Max(1.0, $Size * 0.045)
    $border = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 212, 165, 55), $borderWidth)
    $graphics.DrawPath($border, $path)

    # Trois bougies dorées ascendantes
    $goldColor = [System.Drawing.Color]::FromArgb(255, 244, 196, 84)
    $goldBrush = New-Object System.Drawing.SolidBrush($goldColor)
    $wickWidth = [float][Math]::Max(1.0, $Size * 0.035)
    $goldPen = New-Object System.Drawing.Pen($goldColor, $wickWidth)
    $candles = @(
        @(0.28, 0.62, 0.78, 0.54, 0.86),
        @(0.50, 0.46, 0.66, 0.38, 0.74),
        @(0.72, 0.28, 0.52, 0.20, 0.60)
    )
    foreach ($candle in $candles) {
        $centerX = [float]($candle[0] * $Size)
        $bodyWidth = [float]($Size * 0.11)
        $wickTop = [float]($candle[3] * $Size)
        $wickBottom = [float]($candle[4] * $Size)
        $bodyTop = [float]($candle[1] * $Size)
        $bodyHeight = [float](($candle[2] - $candle[1]) * $Size)
        $graphics.DrawLine($goldPen, $centerX, $wickTop, $centerX, $wickBottom)
        $graphics.FillRectangle($goldBrush, [float]($centerX - $bodyWidth / 2), $bodyTop, $bodyWidth, $bodyHeight)
    }

    $graphics.Dispose()
    $stream = New-Object System.IO.MemoryStream
    $bitmap.Save($stream, [System.Drawing.Imaging.ImageFormat]::Png)
    $bitmap.Dispose()
    return [byte[]]$stream.ToArray()
}

$sizes = @(16, 24, 32, 48, 64, 128, 256)
$images = @()
foreach ($size in $sizes) {
    $images += ,([byte[]](New-IconPng -Size $size))
}

$iconPath = Join-Path $OutputDir "icon.ico"
$stream = [System.IO.File]::Create($iconPath)
$writer = New-Object System.IO.BinaryWriter($stream)
$writer.Write([UInt16]0)
$writer.Write([UInt16]1)
$writer.Write([UInt16]$sizes.Count)
$offset = 6 + 16 * $sizes.Count
for ($i = 0; $i -lt $sizes.Count; $i++) {
    $size = $sizes[$i]
    $bytes = [byte[]]$images[$i]
    $dimension = if ($size -ge 256) { [byte]0 } else { [byte]$size }
    $writer.Write($dimension)
    $writer.Write($dimension)
    $writer.Write([byte]0)
    $writer.Write([byte]0)
    $writer.Write([UInt16]1)
    $writer.Write([UInt16]32)
    $writer.Write([UInt32]$bytes.Length)
    $writer.Write([UInt32]$offset)
    $offset += $bytes.Length
}
foreach ($image in $images) {
    $writer.Write([byte[]]$image)
}
$writer.Close()
$stream.Close()

[System.IO.File]::WriteAllBytes((Join-Path $OutputDir "icon.png"), [byte[]]$images[$sizes.Count - 1])
Write-Host "Icone generee : $iconPath"
