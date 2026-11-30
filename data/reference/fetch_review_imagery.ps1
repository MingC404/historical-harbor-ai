$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Drawing
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$out = Join-Path $root 'data/previews/georef_review'
$service = 'https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer'
$sites = @(
    @{id='C01';name='Fort Hamilton';lon=-74.03242;lat=40.60886;hx=3350;hy=2200;hw=650;hh=650},
    @{id='C02';name='New Utrecht church';lon=-74.000416270615943;lat=40.608395438815634;hx=3700;hy=2200;hw=650;hh=650},
    @{id='C03';name='Billiou house';lon=-74.10000;lat=40.59343;hx=2400;hy=2450;hw=650;hh=650},
    @{id='C04';name='Alice Austen house';lon=-74.06303;lat=40.61513;hx=2850;hy=2050;hw=650;hh=650},
    @{id='K01';name='Old Moravian church';lon=-74.11542;lat=40.58085;hx=2200;hy=2650;hw=650;hh=650},
    @{id='K02';name='Richmond Rd New Dorp Ln search';lon=-74.119787152;lat=40.575823781;hx=2150;hy=2850;hw=650;hh=650},
    @{id='R01';name='Fort Tompkins REBUILT';lon=-74.05637;lat=40.60522;hx=2950;hy=2250;hw=650;hh=650},
    @{id='R02';name='Battery Weed REBUILT';lon=-74.05345;lat=40.60670;hx=3000;hy=2200;hw=650;hh=650}
)
$meta = @()
foreach ($s in $sites) {
    $z=18; $n=[math]::Pow(2,$z); $rad=$s.lat*[math]::PI/180
    $col=[int][math]::Floor(($s.lon+180)/360*$n)-1
    $row=[int][math]::Floor((1-[math]::Log([math]::Tan($rad)+1/[math]::Cos($rad))/[math]::PI)/2*$n)-1
    $size=768; $canvas=New-Object Drawing.Bitmap $size,$size
    $g=[Drawing.Graphics]::FromImage($canvas)
    $urls=@()
    for($dy=0;$dy -lt 3;$dy++){for($dx=0;$dx -lt 3;$dx++){
        $url="$service/tile/$z/$($row+$dy)/$($col+$dx)"; $urls+=$url
        $tile=Join-Path $out "$($s.id)_tile_$($dy)_$($dx).jpg"
        if(-not(Test-Path $tile)){Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 30 -OutFile $tile}
        $im=[Drawing.Image]::FromFile($tile); $g.DrawImageUnscaled($im,$dx*256,$dy*256);$im.Dispose()
    }}
    $g.Dispose();$modern=Join-Path $out "$($s.id)_modern.jpg";$canvas.Save($modern,[Drawing.Imaging.ImageFormat]::Jpeg);$canvas.Dispose()
    $res=0.597164283559817;$origin=20037508.342787
    $xmin=-$origin+$col*256*$res;$ymax=$origin-$row*256*$res
    @($res,0,0,-$res,($xmin+$res/2),($ymax-$res/2)) | ForEach-Object {$_.ToString([Globalization.CultureInfo]::InvariantCulture)} | Set-Content (Join-Path $out "$($s.id)_modern.jgw") -Encoding ASCII
    $historical="https://tile.loc.gov/image-services/iiif/service:gmd:gmd380:g3804:g3804n:ct001258/$($s.hx),$($s.hy),$($s.hw),$($s.hh)/full/0/default.jpg"
    $histpath=Join-Path $out "$($s.id)_historical.jpg"
    if(-not(Test-Path $histpath)){Invoke-WebRequest $historical -UseBasicParsing -TimeoutSec 30 -OutFile $histpath}
    $meta += [pscustomobject]@{id=$s.id;name=$s.name;locator_lon=$s.lon;locator_lat=$s.lat;locator_use='search only; not anchor';historical_x=$s.hx;historical_y=$s.hy;historical_width=$s.hw;historical_height=$s.hh;historical_url=$historical;modern_service=$service;tile_urls=$urls;modern_crs='EPSG:3857';modern_xmin=$xmin;modern_ymax=$ymax;modern_xmax=($xmin+$size*$res);modern_ymin=($ymax-$size*$res);pixel_size=$res;imagery_year=2024;exact_acquisition_day='unknown';access_date='2026-11-28'}
    Write-Output "$($s.id) downloaded"
}
$meta | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $root 'data/reference/review_imagery_manifest.json') -Encoding UTF8

