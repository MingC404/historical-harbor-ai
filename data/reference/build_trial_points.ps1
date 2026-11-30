$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$src=Join-Path $root 'data/previews/georef_review'
$out=Join-Path $root 'data/previews/trial_points'
New-Item -ItemType Directory -Force $out | Out-Null
$manifest=Get-Content (Join-Path $PSScriptRoot 'review_imagery_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
# All positions below were selected by visual interpretation of existing images.
# Source and modern pixels use top-left zero-based pixel indices (pixel centers).
$specs=@(
 @{id='C01-A';source='C01';role='trial_gcp';hx=233;hy=276;mx=285;my=520;radius=150;range='80-150';type='fort-location representative; not a building centroid';basis='Named historic fort symbol, landward road enclosure, shore-side position and surviving historic casemate complex; modern point is a manual representative within that complex, not the LPC marker.';limitation='Changed fort outline and demolished walls; representative-position offset is large; no specific wall corner is asserted.'},
 @{id='C02-R';source='C02';role='trial_gcp';hx=260;hy=280;mx=240;my=360;radius=100;range='50-100';type='old-village road junction; inferred 18th Avenue / 84th Street';basis='Old village street runs NW-SE through aligned houses then meets a NE-SW road at an L/T junction; modern junction southwest of the church has corresponding branch directions and church-block relation.';limitation='Church-building identity remains unresolved; this is a separate nearby road replacement. Road widening and additional modern branches can shift the center.'},
 @{id='C03-R';source='C03';role='trial_gcp';hx=345;hy=332;mx=354;my=279;radius=100;range='50-100';type='foot-of-slope road fork; inferred Richmond Road / Old Town Road';basis='Road follows slope foot with higher terrain west, a southeast branch into the coastal plain and roadside building rows; modern fork northwest of the Billiou site has corresponding topology and relative position.';limitation='Not the Billiou house symbol. Street-name assignment and centerline continuity are inferred; use as a moderate-to-low confidence trial point only.'},
 @{id='K02-A';source='K02';role='independent_check';hx=294;hy=151;mx=429;my=406;radius=80;range='40-80';type='Richmond Road / New Dorp Lane centerline junction';basis='Historical curving through-road at New Dorp meets a southeast branch; modern junction identified by the shared LION node and visually compared with road centerlines; no traffic-island anchor.';limitation='Historical branch intersection remains approximate; widening can move the geometric center. Kept out of fitting. Supersedes the old rough search hint (2410,3030).'}
)
$rows=@()
$font=New-Object Drawing.Font 'Arial',15
$small=New-Object Drawing.Font 'Arial',11
$pen=New-Object Drawing.Pen ([Drawing.Color]::Red),2
$halo=New-Object Drawing.Pen ([Drawing.Color]::White),5
function Mark($g,$x,$y,$label){
 $g.DrawEllipse($halo,[single]($x-12),[single]($y-12),24,24)
 $g.DrawEllipse($pen,[single]($x-12),[single]($y-12),24,24)
 $g.DrawLine($halo,[single]($x-20),[single]$y,[single]($x+20),[single]$y)
 $g.DrawLine($halo,[single]$x,[single]($y-20),[single]$x,[single]($y+20))
 $g.DrawLine($pen,[single]($x-20),[single]$y,[single]($x+20),[single]$y)
 $g.DrawLine($pen,[single]$x,[single]($y-20),[single]$x,[single]($y+20))
 $g.FillRectangle([Drawing.Brushes]::White,[single]($x+22),[single]($y-26),95,23)
 $g.DrawString($label,$small,[Drawing.Brushes]::Red,[single]($x+24),[single]($y-25))
}
foreach($s in $specs){
 $a=$manifest | Where-Object id -EQ $s.source
 $sx=$a.historical_x+$s.hx;$sy=$a.historical_y+$s.hy
 $x=$a.modern_xmin+($s.mx+0.5)*$a.pixel_size
 $y=$a.modern_ymax-($s.my+0.5)*$a.pixel_size
 $lon=$x/6378137*180/[Math]::PI;$lat=(2*[Math]::Atan([Math]::Exp($y/6378137))-[Math]::PI/2)*180/[Math]::PI
 $rows += [pscustomobject]@{id=$s.id;parent_candidate=$s.source;role=$s.role;correspondence_class='reasonable_approximation';identity_level=$(if($s.source -eq 'C01'){'named site correspondence confirmed; anchor approximate'}else{'contextually inferred; not independently confirmed'});source_pixel_x=$sx;source_pixel_y=$sy;position_uncertainty_ground_m=$s.range;uncertainty_interpretation='rough horizontal radius; judgment, not confidence interval or measurement';source_pixel_convention='top-left zero-based pixel index, y down';target_x_3857=[Math]::Round($x,1);target_y_3857=[Math]::Round($y,1);target_crs='EPSG:3857';target_lon=[Math]::Round($lon,6);target_lat=[Math]::Round($lat,6);lonlat_crs='EPSG:4326';modern_mosaic_pixel_x=$s.mx;modern_mosaic_pixel_y=$s.my;anchor_definition=$s.type;selection_basis=$s.basis;uncertainty_ground_m_judgment=$s.range;uncertainty_conservative_radius_m=$s.radius;uncertainty_kind='expert visual judgment, not a confidence interval or measured accuracy';limitations=$s.limitation;modern_reference='NYC OTI 2024 orthophoto; acquisition day unknown';context_image="data/previews/trial_points/$($s.id)_context.png";click_image="data/previews/trial_points/$($s.id)_click.png";status='suggested for exploratory manual review; not surveyed; not human-approved';date='2026-11-28'}
 $h=[Drawing.Image]::FromFile((Join-Path $src "$($s.source)_historical.jpg"))
 $m=[Drawing.Image]::FromFile((Join-Path $src "$($s.source)_modern.jpg"))
 $c=New-Object Drawing.Bitmap 1490,970;$g=[Drawing.Graphics]::FromImage($c);$g.Clear([Drawing.Color]::White)
 $g.DrawString("$($s.id) | $($s.role) | APPROXIMATE, NOT SURVEYED",$font,[Drawing.Brushes]::Black,20,12)
 $g.DrawString('LOC 1845 | original scan pixels',$small,[Drawing.Brushes]::Black,20,50)
 $g.DrawString('NYC OTI 2024 | EPSG:3857',$small,[Drawing.Brushes]::Black,700,50)
 $g.DrawImageUnscaled($h,20,80);$g.DrawImageUnscaled($m,700,80)
 Mark $g (20+$s.hx) (80+$s.hy) $s.id;Mark $g (700+$s.mx) (80+$s.my) $s.id
 $g.DrawString("Source ($sx, $sy) | target ($([Math]::Round($x,1)), $([Math]::Round($y,1))) EPSG:3857",$small,[Drawing.Brushes]::Black,20,885)
 $g.DrawString("Uncertainty: $($s.range) ground metres (judgment only). Panels have different scales.",$small,[Drawing.Brushes]::Black,20,920)
 $c.Save((Join-Path $out "$($s.id)_context.png"),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$c.Dispose()
 $hcrop=New-Object Drawing.Rectangle ([Math]::Max(0,$s.hx-100)),([Math]::Max(0,$s.hy-100)),200,200
 $mcrop=New-Object Drawing.Rectangle ([Math]::Max(0,$s.mx-140)),([Math]::Max(0,$s.my-140)),280,280
 $c=New-Object Drawing.Bitmap 1700,1040;$g=[Drawing.Graphics]::FromImage($c);$g.Clear([Drawing.Color]::White)
 $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::NearestNeighbor;$g.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::Half
 $g.DrawString("$($s.id) | suggested click positions | $($s.role)",$font,[Drawing.Brushes]::Black,20,12)
 $g.DrawString('Historical 4x display enlargement',$small,[Drawing.Brushes]::Black,20,55)
 $g.DrawString('Modern 3x display enlargement',$small,[Drawing.Brushes]::Black,860,55)
 $g.DrawImage($h,(New-Object Drawing.Rectangle 20,90,800,800),$hcrop,[Drawing.GraphicsUnit]::Pixel)
 $g.DrawImage($m,(New-Object Drawing.Rectangle 860,90,840,840),$mcrop,[Drawing.GraphicsUnit]::Pixel)
 Mark $g (20+($s.hx-$hcrop.X+0.5)*4) (90+($s.hy-$hcrop.Y+0.5)*4) $s.id
 Mark $g (860+($s.mx-$mcrop.X+0.5)*3) (90+($s.my-$mcrop.Y+0.5)*3) $s.id
 $g.DrawString("Original pixel ($sx, $sy), top-left origin, y down. Historical detail box x=$($a.historical_x+$hcrop.X), y=$($a.historical_y+$hcrop.Y), w=200, h=200.",$small,[Drawing.Brushes]::Black,20,947)
 $g.DrawString("Target X=$([Math]::Round($x,1)), Y=$([Math]::Round($y,1)) EPSG:3857 | uncertainty $($s.range) ground m; coordinates do NOT imply survey accuracy.",$small,[Drawing.Brushes]::Black,20,980)
 $g.DrawString('No image was georeferenced. Red crosses indicate interpretive suggestions only.',$small,[Drawing.Brushes]::Black,20,1010)
 $c.Save((Join-Path $out "$($s.id)_click.png"),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$c.Dispose();$h.Dispose();$m.Dispose()
}
$rows | Export-Csv (Join-Path $root 'data/narrows_trial_points.csv') -NoTypeInformation -Encoding UTF8
$gcp=@($rows | Where-Object role -EQ 'trial_gcp')
$area=0.5*[Math]::Abs(($gcp[1].source_pixel_x-$gcp[0].source_pixel_x)*($gcp[2].source_pixel_y-$gcp[0].source_pixel_y)-($gcp[2].source_pixel_x-$gcp[0].source_pixel_x)*($gcp[1].source_pixel_y-$gcp[0].source_pixel_y))
Write-Output "Trial GCPs: $($gcp.Count); historical triangle area $area pixels squared; no transformation fitted."
$font.Dispose();$small.Dispose();$pen.Dispose();$halo.Dispose()


