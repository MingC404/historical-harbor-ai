$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$dir=Join-Path $root 'data/previews/georef_review'
$manifest=Get-Content (Join-Path $PSScriptRoot 'review_imagery_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$wkt='PROJCS["WGS_1984_Web_Mercator_Auxiliary_Sphere",GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137,298.257223563]],PRIMEM["Greenwich",0],UNIT["Degree",0.0174532925199433]],PROJECTION["Mercator_Auxiliary_Sphere"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["Central_Meridian",0],PARAMETER["Standard_Parallel_1",0],PARAMETER["Auxiliary_Sphere_Type",0],UNIT["Meter",1],AUTHORITY["EPSG","3857"]]'
foreach($a in $manifest){
    $canvas=New-Object Drawing.Bitmap 1490,970
    $g=[Drawing.Graphics]::FromImage($canvas);$g.Clear([Drawing.Color]::White)
    $font=New-Object Drawing.Font 'Arial',16
    $small=New-Object Drawing.Font 'Arial',12
    $brush=[Drawing.Brushes]::Black
    $g.DrawString("$($a.id) | $($a.name) | MANUAL REVIEW ONLY",$font,$brush,20,12)
    $g.DrawString('LOC 1845: historical search window',$small,$brush,20,50)
    $g.DrawString('NYC OTI 2024 orthophoto: EPSG:3857',$small,$brush,700,50)
    $h=[Drawing.Image]::FromFile((Join-Path $dir "$($a.id)_historical.jpg"))
    $m=[Drawing.Image]::FromFile((Join-Path $dir "$($a.id)_modern.jpg"))
    $g.DrawImageUnscaled($h,20,80);$g.DrawImageUnscaled($m,700,80)
    $mx=6378137*$a.locator_lon*[Math]::PI/180
    $my=6378137*[Math]::Log([Math]::Tan([Math]::PI/4+$a.locator_lat*[Math]::PI/360))
    $px=700+($mx-$a.modern_xmin)/$a.pixel_size;$py=80+($a.modern_ymax-$my)/$a.pixel_size
    $pen=New-Object Drawing.Pen ([Drawing.Color]::Yellow),3
    $g.DrawEllipse($pen,[single]($px-18),[single]($py-18),36,36)
    $g.FillRectangle([Drawing.Brushes]::White,700,850,768,24)
    $g.DrawString('Yellow circle = GIS/site locator, NOT a control-point anchor.',$small,$brush,700,851)
    $g.DrawString("Original pixels: x=$($a.historical_x), y=$($a.historical_y), w=$($a.historical_width), h=$($a.historical_height)",$small,$brush,20,750)
    $g.DrawString('Historical building identity / exact anchor require review.',$small,$brush,20,778)
    $g.DrawString('Panels have DIFFERENT scales. Neither image has been fitted to the other.',$small,$brush,20,885)
    $g.DrawString('2024 capture year; exact acquisition day unknown. All proposed pairs remain unconfirmed.',$small,$brush,20,915)
    $canvas.Save((Join-Path $dir "$($a.id)_pair.png"),[Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose();$h.Dispose();$m.Dispose();$canvas.Dispose();$font.Dispose();$small.Dispose();$pen.Dispose()
    $wkt | Set-Content (Join-Path $dir "$($a.id)_modern.prj") -Encoding ASCII
}
