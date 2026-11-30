"""Render a presentation pair using the EXISTING all-four affine; never fit points."""
from pathlib import Path
import csv,json,math
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import map_coordinates
root=Path(__file__).resolve().parents[1]
assets=root/'docs/assets'
meta=json.loads((assets/'modern-harbor-overview.json').read_text(encoding='utf-8-sig'))
rows=list(csv.DictReader((root/'data/diagnostics/affine_loocv/affine_coefficients.csv').open(encoding='utf-8-sig')))
fit=[r for r in rows if r['model']=='all_4_least_squares']
assert len(fit)==2
coef={r['output']:np.array([float(r[k]) for k in ['intercept','coefficient_pixel_x','coefficient_pixel_y_down']]) for r in fit}
offset=np.array([coef['E_32618'][0],coef['N_32618'][0]])
linear=np.array([coef['E_32618'][1:],coef['N_32618'][1:]])
inverse=np.linalg.inv(linear) # Invert saved coefficients for image sampling; no parameter estimation.
e=meta['export_extent'];modern=Image.open(assets/'modern-harbor-overview.jpg');mw,mh=modern.size
rx=(e['xmax']-e['xmin'])/mw;ry=(e['ymax']-e['ymin'])/mh
merc=Transformer.from_crs(4326,3857,always_xy=True)
# Display window: Upper Bay, Narrows and the central Lower Bay. No paper-margin fitting.
west,south,east,north=-74.18,40.48,-73.90,40.74
xmin,ymin=merc.transform(west,south);xmax,ymax=merc.transform(east,north)
left=max(0,math.floor((xmin-e['xmin'])/rx));right=min(mw,math.ceil((xmax-e['xmin'])/rx))
top=max(0,math.floor((e['ymax']-ymax)/ry));bottom=min(mh,math.ceil((e['ymax']-ymin)/ry))
width,height=right-left,bottom-top
extent=dict(xmin=e['xmin']+left*rx,ymax=e['ymax']-top*ry,xmax=e['xmin']+right*rx,ymin=e['ymax']-bottom*ry)
modern.crop((left,top,right,bottom)).save(assets/'harbor-common-modern.jpg',quality=95)
Image.MAX_IMAGE_PIXELS=None
original=Image.open(root/'data/raw/loc_2004629241_ct001258.jp2').convert('RGB')
source=np.asarray(original)
result=np.zeros((height,width,4),dtype=np.uint8)
project=Transformer.from_crs(3857,32618,always_xy=True)
for start in range(0,height,100):
 end=min(height,start+100)
 x=extent['xmin']+(np.arange(width)+.5)*rx
 y=extent['ymax']-(np.arange(start,end)+.5)*ry
 xx,yy=np.meshgrid(x,y);ee,nn=project.transform(xx,yy)
 u=inverse[0,0]*(ee-offset[0])+inverse[0,1]*(nn-offset[1])
 v=inverse[1,0]*(ee-offset[0])+inverse[1,1]*(nn-offset[1])
 valid=(u>=0)&(u<=original.width-1)&(v>=0)&(v<=original.height-1)
 for channel in range(3):result[start:end,:,channel]=map_coordinates(source[:,:,channel],[v,u],order=1,mode='constant',cval=0,prefilter=False)
 result[start:end,:,3]=valid.astype(np.uint8)*255
Image.fromarray(result).save(assets/'harbor-common-historical.png',optimize=True)
record={'purpose':'Two maps display only; reuse of existing all-four least-squares affine, no refit, no new control points, no local shoreline adjustments','historical_source':'data/raw/loc_2004629241_ct001258.jp2','historical_size':list(original.size),'coefficient_source':'data/diagnostics/affine_loocv/affine_coefficients.csv','model':'all_4_least_squares','coefficient_rows':fit,'fit_crs':'EPSG:32618','display_crs':'EPSG:3857','extent':extent,'dimensions':[width,height],'modern_original':'docs/assets/modern-harbor-overview.jpg','modern_pixel_crop_ltrb':[left,top,right,bottom],'requested_display_bounds_wsen':[west,south,east,north],'source_coordinate_convention':'Raw indices refer to pixel centers; top-left center (0,0), y down. Destination samples use target pixel centers. No half-pixel offset added to affine inputs.','processing':'Use inverse saved affine after target CRS conversion for historical bilinear display sampling. Modern crop is on original image pixel edges, no stretching. A single existing global affine is reused; no local deformation or shoreline matching.','limitations':'Four approximate points near the Narrows; larger-extent extrapolation remains exploratory and local differences remain. This display is not a new accuracy assessment.'}
(assets/'harbor-common-frame.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps({'dimensions':[width,height],'extent':extent,'valid_fraction':float((result[:,:,3]>0).mean())}))
