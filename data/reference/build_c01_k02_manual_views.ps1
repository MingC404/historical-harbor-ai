$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$src=Join-Path $root 'data/previews/georef_review'
$out=Join-Path $src 'manual_c01_k02'
New-Item -ItemType Directory -Force $out | Out-Null
$manifest=Get-Content (Join-Path $PSScriptRoot 'review_imagery_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$specs=@(
 @{id='C01';h=@(160,210,220,160);m=@(130,330,440,430);hs=4;ms=2},
 @{id='K02';h=@(150,50,300,300);m=@(290,260,300,300);hs=3;ms=3}
)
$font=New-Object Drawing.Font 'Arial',16
$small=New-Object Drawing.Font 'Arial',12
$pen=New-Object Drawing.Pen ([Drawing.Color]::OrangeRed),3
$records=@()
foreach($s in $specs){
 $a=$manifest | Where-Object id -EQ $s.id
 $h=[Drawing.Image]::FromFile((Join-Path $src "$($s.id)_historical.jpg"))
 $m=[Drawing.Image]::FromFile((Join-Path $src "$($s.id)_modern.jpg"))
 $c=New-Object Drawing.Bitmap 1490,970
 $g=[Drawing.Graphics]::FromImage($c);$g.Clear([Drawing.Color]::White)
 $g.DrawString("$($s.id) CONTEXT | boxes show detail windows, NOT anchors",$font,[Drawing.Brushes]::Black,20,12)
 $g.DrawString('LOC 1845 | original pixels',$small,[Drawing.Brushes]::Black,20,50)
 $g.DrawString('NYC OTI 2024 | EPSG:3857',$small,[Drawing.Brushes]::Black,700,50)
 $g.DrawImageUnscaled($h,20,80);$g.DrawImageUnscaled($m,700,80)
 $g.DrawRectangle($pen,20+$s.h[0],80+$s.h[1],$s.h[2],$s.h[3])
 $g.DrawRectangle($pen,700+$s.m[0],80+$s.m[1],$s.m[2],$s.m[3])
 $g.DrawString("Historical window: [$($a.historical_x),$($a.historical_x+$a.historical_width)) x [$($a.historical_y),$($a.historical_y+$a.historical_height))",$small,[Drawing.Brushes]::Black,20,755)
 $g.DrawString('Different panel scales. No historical-modern point pair is confirmed.',$small,[Drawing.Brushes]::Black,20,890)
 $g.DrawString('Fort Lafayette / changing shorelines are excluded from control-point selection.',$small,[Drawing.Brushes]::Black,20,920)
 $c.Save((Join-Path $out "$($s.id)_context.png"),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$c.Dispose()
 $c=New-Object Drawing.Bitmap 1880,1080
 $g=[Drawing.Graphics]::FromImage($c);$g.Clear([Drawing.Color]::White)
 $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
 $g.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::Half
 $g.DrawString("$($s.id) DETAIL | existing pixels enlarged; no extra detail generated",$font,[Drawing.Brushes]::Black,20,12)
 $g.DrawString("Historical $($s.hs)x nearest-neighbor",$small,[Drawing.Brushes]::Black,20,55)
 $g.DrawString("Modern $($s.ms)x nearest-neighbor",$small,[Drawing.Brushes]::Black,960,55)
 $hr=New-Object Drawing.Rectangle $s.h[0],$s.h[1],$s.h[2],$s.h[3]
 $mr=New-Object Drawing.Rectangle $s.m[0],$s.m[1],$s.m[2],$s.m[3]
 $hd=New-Object Drawing.Rectangle 20,90,($s.h[2]*$s.hs),($s.h[3]*$s.hs)
 $md=New-Object Drawing.Rectangle 960,90,($s.m[2]*$s.ms),($s.m[3]*$s.ms)
 $g.DrawImage($h,$hd,$hr,[Drawing.GraphicsUnit]::Pixel)
 $g.DrawImage($m,$md,$mr,[Drawing.GraphicsUnit]::Pixel)
 $hx=$a.historical_x+$s.h[0];$hy=$a.historical_y+$s.h[1]
 $g.DrawString("Original scan: x=[$hx,$($hx+$s.h[2])), y=[$hy,$($hy+$s.h[3]))",$small,[Drawing.Brushes]::Black,20,1010)
 $g.DrawString('No crosshair = no precise anchor claimed. Panels have different scales.',$small,[Drawing.Brushes]::Black,20,1040)
 $c.Save((Join-Path $out "$($s.id)_detail.png"),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$c.Dispose()
 $records += [pscustomobject]@{id=$s.id;historical_source="data/previews/georef_review/$($s.id)_historical.jpg";modern_source="data/previews/georef_review/$($s.id)_modern.jpg";historical_original_x=$hx;historical_original_y=$hy;historical_width=$s.h[2];historical_height=$s.h[3];modern_mosaic_x=$s.m[0];modern_mosaic_y=$s.m[1];modern_width=$s.m[2];modern_height=$s.m[3];modern_crs='EPSG:3857';modern_xmin=($a.modern_xmin+$s.m[0]*$a.pixel_size);modern_ymax=($a.modern_ymax-$s.m[1]*$a.pixel_size);modern_xmax=($a.modern_xmin+($s.m[0]+$s.m[2])*$a.pixel_size);modern_ymin=($a.modern_ymax-($s.m[1]+$s.m[3])*$a.pixel_size);historical_zoom=$s.hs;modern_zoom=$s.ms;method='local crop and nearest-neighbor display enlargement only';anchor_status='unconfirmed';date='2026-11-28'}
 $h.Dispose();$m.Dispose()
}
$records | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $out 'view_manifest.json') -Encoding UTF8
$font.Dispose();$small.Dispose();$pen.Dispose()
