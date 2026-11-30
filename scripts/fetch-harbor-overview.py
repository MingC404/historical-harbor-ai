"""Download one bounded map export for the presentation; no registration or GCP work."""
import io,json,math,urllib.request
from pathlib import Path
from urllib.parse import urlencode
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'docs/assets';out.mkdir(exist_ok=True)
service='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
# Harbor context only: chosen display bounds, not historical georeferencing.
bounds=[-74.28,40.43,-73.80,40.82]
def merc(lon,lat):return (6378137*math.radians(lon),6378137*math.log(math.tan(math.pi/4+math.radians(lat)/2)))
xmin,ymin=merc(*bounds[:2]);xmax,ymax=merc(*bounds[2:]);width=2200;height=round(width*(ymax-ymin)/(xmax-xmin))
params=dict(bbox=','.join(map(str,[xmin,ymin,xmax,ymax])),bboxSR=3857,imageSR=3857,size=f'{width},{height}',format='jpg',f='pjson',dpi=96)
export_url=service+'/export?'+urlencode(params)
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'HistoricalHarborCoursePresentation/1.0'}),timeout=60) as r:return r.read()
meta=json.loads(get(service+'?f=pjson'));response=json.loads(get(export_url))
if 'error' in response:raise RuntimeError(response['error'])
raw=get(response['href']);im=Image.open(io.BytesIO(raw));im.verify();(out/'modern-harbor-overview.jpg').write_bytes(raw)
record={'source':'Esri World Imagery','service_url':service,'source_page':'https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9','request_url':export_url,'actual_download_url':response['href'],'requested_bounds_epsg4326_wsen':bounds,'export_extent':response['extent'],'crs':'EPSG:3857','dimensions':[response['width'],response['height']],'imagery_year':None,'imagery_year_note':'Mosaic acquisition years not established; not labeled 2024.','attribution':meta['copyrightText'],'access_date':'2026-11-29','purpose':'Static presentation overview only; not an analysis reference or registered historical map.','method':'Single bounded map export; no screenshot, tile scraping, fitting or GCP modification.','nyc_official_first_attempt':{'url':'https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer/tile/10/385/301','outcome':'Accessible but coverage-probe image has large unfilled areas outside NYC imagery coverage; unsuitable for full harbor overview.','probe_file':'.cache/site-qa/nyc-overview-coverage.jpg'},'usage_page':'https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9'}
(out/'modern-harbor-overview.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps({'saved':str(out/'modern-harbor-overview.jpg'),'dimensions':record['dimensions'],'attribution':record['attribution']}))
