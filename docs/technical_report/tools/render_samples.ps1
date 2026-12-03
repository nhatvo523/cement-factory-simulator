param([Parameter(Mandatory=$true)][string]$InputDir, [string]$Edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", [string]$BaselineDir)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$renderProfile = Join-Path $env:TEMP 'cement-review-diagram-edge'
$beforeAfter = Join-Path $env:TEMP 'cement-flat-before-after'
New-Item -ItemType Directory -Force $beforeAfter | Out-Null
foreach ($name in 'overview','z01','Hinh_2.3','z34','gas','Hinh_3.1') {
    $svg = Get-Item (Join-Path $InputDir "$name.svg")
    [xml]$source = Get-Content -Raw $svg
    $height = [int]$source.svg.height
    $capture = Join-Path $env:TEMP "cement-final-$name.png"
    Start-Process $Edge -ArgumentList @('--headless','--disable-gpu','--no-first-run',
        '--hide-scrollbars', ('--user-data-dir="{0}"' -f $renderProfile),
        '--force-device-scale-factor=2.5',"--window-size=800,$height",
        ('--screenshot="{0}"' -f $capture), ([uri]$svg.FullName).AbsoluteUri) -Wait -WindowStyle Hidden
    $img = [Drawing.Bitmap]::new($capture)
    try {
        if ($img.Width -ne 2000 -or $img.Height -ne [Math]::Ceiling(2.5*$height)) {
            throw "Unexpected screenshot dimensions for $name"
        }
        $img.SetResolution(300,300)
        $img.Save((Join-Path $InputDir "$name.png"),[Drawing.Imaging.ImageFormat]::Png)
        if (-not $BaselineDir) { continue }
        $baseline = switch ($name) { 'Hinh_3.1' {'architecture'} 'Hinh_2.3' {'z02'} default {$name} }
        $old = [Drawing.Bitmap]::new((Join-Path $BaselineDir "$baseline.png"))
        $pair = [Drawing.Bitmap]::new(1600,1050)
        $ctx = [Drawing.Graphics]::FromImage($pair)
        $font = [Drawing.Font]::new('Arial',20)
        try {
            $ctx.Clear([Drawing.Color]::White)
            $ctx.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
            $ctx.DrawString('Before',$font,[Drawing.Brushes]::Black,15,10)
            $ctx.DrawString('After',$font,[Drawing.Brushes]::Black,815,10)
            $x = 0
            foreach ($item in $old,$img) {
                $scale = [Math]::Min(770/$item.Width,985/$item.Height)
                $w = [int]($scale*$item.Width)
                $h = [int]($scale*$item.Height)
                $ctx.DrawImage($item,[Drawing.Rectangle]::new(($x+[int]((800-$w)/2)),55,$w,$h))
                $x += 800
            }
            $pair.Save((Join-Path $beforeAfter "$name.png"),[Drawing.Imaging.ImageFormat]::Png)
        } finally {
            $font.Dispose()
            $ctx.Dispose()
            $pair.Dispose()
            $old.Dispose()
        }
    } finally {
        $img.Dispose()
    }
}
