$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$m=Get-Content (Join-Path $PSScriptRoot 'review_imagery_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$notes=@{
 C01=@('control_candidate_site','Fort Hamilton','现存原堡垒部分；精确点待核','原图堡垒符号约(3583,2476)，不是已确认墙角','陆侧V形caponier原墙基尖端或与旧外墙交接角；工程图核实后才选一个','LPC LP-0953：1825–1831；海向墙拆除、1937–1938改建、桥建移除北端；Army记载caponier仍存','地点较强；精确锚点低','海图符号能否解析同一墙角；原墙基平面和改建界线；正射屋檐/地面偏移','https://s-media.nyc.gov/agencies/lpc/lp/0953.pdf | https://history.army.mil/Army-Museum-Enterprise/Find-an-Army-Museum/Harbor-Defense-Museum/','LPC LP-00953')
 C02=@('control_candidate_site','New Utrecht Reformed Church','旧教堂候选；不是1892 parish house','New Utrecht村内建筑群搜索窗；历史教堂符号未唯一识别','1828石质教堂临18th Avenue正立面北端原墙基地面角；待平面图核定','LPC LP-0172E：教堂1828；parish house1892；现代仅以church所在LPC扩展地标地点作查找','建筑年代中等；历史符号与点位低','不能把parish house或Liberty Pole当旧教堂；须确认1845符号身份及原墙角','https://s-media.nyc.gov/agencies/lpc/lp/0172E.pdf','LPC LP-00172E')
 C03=@('control_candidate_site','Billiou-Stillwell-Perine House','扩大至Dongan Hills的候选线索','Richmond Road沿线房屋搜索窗；历史符号未唯一识别','靠Richmond Road前部石砌翼原墙基临街端角；需平面图分翼','LPC LP-0380列出约1679及1700/1750/1790/1830增建；主体早于主图','低；未形成精确点对','各翼次序、1845符号身份、树木遮挡；不得以屋顶中心或地块中心代墙角','https://s-media.nyc.gov/agencies/lpc/lp/0380.pdf','LPC LP-00380')
 C04=@('control_candidate_site','Alice Austen House','原宅仍存但1846及以后扩建','Staten Island东岸房屋搜索窗；历史符号未唯一识别','1844以前西侧石砌厨房翼的西端原墙基地面角；待平面图确认','LPC LP-0371：1844为L形、1846北翼增建为T形；馆方说明长期改造及1984–1985修复','低；不能使用今日整体轮廓','海图房屋身份；原翼角能否从正射辨认；禁用外廊与1846北翼','https://s-media.nyc.gov/agencies/lpc/lp/0371.pdf | https://aliceausten.org/home-and-museum/','LPC LP-00371')
 K01=@('check_candidate_site','Old New Dorp Moravian Church','预留检查线索；不参加任何拟合','New Dorp旧教堂搜索窗；历史建筑未唯一识别','旧教堂前立面原墙基端角；先核实原建筑及朝向','LPC GIS给出旧教堂地点；LP-01030状态NOT DESIGNATED，不构成年代或连续性证明','低；仅保留查找线索','1763旧建筑是否原址；1844/1845新旧教堂混淆；主图地形调查年代；没有可用点对','https://services5.arcgis.com/Oos4pNA2538iVFA1/ArcGIS/rest/services/Landmark_List_Points/FeatureServer/0','LPC LP-01030 NOT DESIGNATED')
 K02=@('check_candidate_site','Richmond Road x New Dorp Lane','预留检查线索；不参加任何拟合','原图New Dorp西侧T形路口约(2410,3030)，仅搜索位置','两道路原中心线的几何交点；不取交通岛、路缘、斑马线','LPC收录考古报告说明早期道路；现代LION两街共享端点，不证明历史交点未变','低；道路身份有线索但平面连续性未核','路口拓宽/平移、旧道路名称及中间年代地籍；现代共享节点仅定位','https://s-media.nyc.gov/agencies/lpc/arch_reports/2053.pdf | https://s-media.nyc.gov/agencies/lpc/arch_reports/1877.pdf','Official LION common endpoint; output EPSG:4326')
 R01=@('excluded_rebuilt','Fort Tompkins','排除；1845以后重建','旧Ft Tompkins图示范围','无；不采用现存墙角或中心','NPS：1859–1876重建，替代1814旧堡','高可信排除；不是可靠控制点','如追查旧址须工程图；同名和同址不代表同一墙角','https://www.nps.gov/gate/learn/historyculture/ftwad.htm','LPC LP-00824')
 R02=@('excluded_rebuilt','Fort Richmond / Battery Weed','排除；1845以后重建','Ft Tompkins附近原岸防堡范围；原Fort Richmond身份需工程图','无；不采用今Battery Weed半六角墙角或中心','NPS：1847–1862重建；之后多次更名','高可信排除；不是可靠控制点','现代形状与1845不同；现代近似地点仅用于重建反例','https://www.nps.gov/gate/learn/historyculture/ftwad.htm','Approximate visual locator; not an LPC survey anchor')
}
$rows=foreach($a in $m){
 $n=$notes[$a.id]
 [pscustomobject]@{id=$a.id;proposed_role=$n[0];name=$n[1];status=$n[2];human_approved='no';historical_map='LOC 2004629241 ct001258';historical_position=$n[3];historical_search_x=$a.historical_x;historical_search_y=$a.historical_y;historical_search_width=$a.historical_width;historical_search_height=$a.historical_height;historical_anchor_pixel_x='';historical_anchor_pixel_y='';historical_pixel_convention='original scan; top-left zero; x right y down; bounds half-open';modern_reference='NYC OTI Orthos 2024';modern_imagery_year=2024;modern_acquisition_day='unknown';modern_raster_crs='EPSG:3857';modern_locator_lon=$a.locator_lon;modern_locator_lat=$a.locator_lat;modern_locator_crs='EPSG:4326';modern_locator_source=$n[9];modern_locator_is_anchor='no';proposed_exact_anchor=$n[4];modern_anchor_x='';modern_anchor_y='';anchor_crs='not_assigned';continuity_evidence=$n[5];confidence=$n[6];unresolved=$n[7];evidence_urls=$n[8];pair_image="data/previews/georef_review/$($a.id)_pair.png";reference_manifest='data/reference/review_imagery_manifest.json';review_date='2026-11-28';reviewer_decision='pending'}
}
$rows | Export-Csv (Join-Path $root 'data/narrows_candidates.csv') -NoTypeInformation -Encoding UTF8
$assets=@()
$base='https://tile.loc.gov/image-services/iiif/service:gmd:gmd380:g3804:g3804n:ct001258'
$extra=@(
 @('loc_half.jpg','full/pct:50','full scan scaled 50 percent'),
 @('loc_title_notes.jpg','7300,200,3100,1600/full','x7300 y200 w3100 h1600'),
 @('loc_scale.jpg','600,5800,2400,900/full','x600 y5800 w2400 h900'),
 @('loc_top_graticule.jpg','0,0,10583,300/full','x0 y0 w10583 h300'),
 @('loc_longitude_survey_notes.jpg','250,1350,1400,1000/full','x250 y1350 w1400 h1000'),
 @('loc_narrows_east.jpg','3000,1900,1100,900/full','x3000 y1900 w1100 h900'),
 @('loc_narrows_west.jpg','2800,1800,650,1000/full','x2800 y1800 w650 h1000'),
 @('loc_new_utrecht.jpg','3700,1900,850,850/full','x3700 y1900 w850 h850'),
 @('loc_staten_inland.jpg','2200,2000,1100,1200/full','x2200 y2000 w1100 h1200')
)
foreach($a in $extra){$assets += [pscustomobject]@{asset="data/previews/georef_review/$($a[0])";source_url="$base/$($a[1])/0/default.jpg";type='official_historical_derivative';date='1845 publication; survey varies';crs='unknown historical projection/datum';bounds=$a[2];access_date='2026-11-28'}}
foreach($a in $m){
 $assets += [pscustomobject]@{asset="data/previews/georef_review/$($a.id)_historical.jpg";source_url=$a.historical_url;type='official_historical_derivative';date='1845 publication; survey varies';crs='unknown historical projection/datum';bounds="x$($a.historical_x) y$($a.historical_y) w$($a.historical_width) h$($a.historical_height)";access_date='2026-11-28'}
 $assets += [pscustomobject]@{asset="data/previews/georef_review/$($a.id)_modern.jpg";source_url=($a.tile_urls -join ' | ');type='unaltered_tiles_mosaic';date='2024 acquisition year; day unknown';crs='EPSG:3857';bounds="$($a.modern_xmin),$($a.modern_ymin),$($a.modern_xmax),$($a.modern_ymax)";access_date='2026-11-28'}
 $assets += [pscustomobject]@{asset="data/previews/georef_review/$($a.id)_pair.png";source_url="local composition of $($a.id)_historical.jpg and $($a.id)_modern.jpg";type='review_layout_not_georeferenced';date='2026-11-28';crs='none; mixed panels';bounds='not a spatially registered raster';access_date='2026-11-28'}
}
foreach($id in @('0953','0380','0172E','0371')){$assets += [pscustomobject]@{asset="data/reference/lpc_$id.pdf";source_url="https://s-media.nyc.gov/agencies/lpc/lp/$id.pdf";type='official_designation_report';date=(@{'0953'='1977-03-08';'0380'='1967-02-28';'0172E'='1998-01-13';'0371'='1971-11-09'}[$id]);crs='not applicable';bounds='not applicable';access_date='2026-11-28'}}
$assets | Export-Csv (Join-Path $PSScriptRoot 'review_assets.csv') -NoTypeInformation -Encoding UTF8


