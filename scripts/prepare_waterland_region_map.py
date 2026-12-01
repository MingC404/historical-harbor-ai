"""Build pixel-aligned map display assets from existing masks; no training or annotation edits."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from waterland_data import read_json,write_json,sha256
root=Path(__file__).resolve().parents[1];p=root/'data/annotations/narrows_v1';out=root/'docs/assets/waterland_run'
m=read_json(p/'manifest.json');source=root/m['source']['path'];protected={str(f):sha256(f) for f in [p/'manifest.json',*list((p/'masks').glob('*.png')),*list((p/'annotations').glob('*.json'))]}
Image.MAX_IMAGE_PIXELS=100_000_000
with Image.open(source) as im:
 assert list(im.size)==m['source_dimensions']
 full=im.convert('RGB');full.thumbnail((4800,4800),Image.Resampling.LANCZOS);full.save(out/'historical_map_clear.jpg',quality=92,optimize=True)
regions=[]
for r in m['regions']:
 mask=np.asarray(Image.open(p/r['mask']));x,y,x2,y2=r['bounds'];assert mask.shape==(y2-y,x2-x)==(768,768)
 rgba=np.zeros((*mask.shape,4),dtype=np.uint8)
 for label,color in [(0,(69,133,168)),(1,(209,177,113)),(255,(170,170,170))]:rgba[mask==label]=(*color,115)
 name=r['id']+'_manual_overlay.png';Image.fromarray(rgba).save(out/name)
 regions.append({'id':r['id'],'split':r['split'],'bounds':r['bounds'],'size':[768,768],'overlay':name,'mask_sha256':sha256(p/r['mask'])})
data={'source_dimensions':m['source_dimensions'],'base_image':'historical_map_clear.jpg','base_image_size':list(full.size),'source_sha256':sha256(source),'opacity':115/255,'regions':regions,'fort_symbol':[3515,2485],'joint_viewbox':[1300,1100,4200,3500],'coordinate_convention':m['source_coordinate_convention']}
write_json(out/'region_map_manifest.json',data)
(root/'docs/region-map-data.js').write_text('window.WATERLAND_MAP='+__import__('json').dumps(data)+';\n',encoding='utf-8')
assert all(sha256(f)==h for f,h in protected.items())
print('Map assets created from raw LOC scan and actual regional masks; protected inputs unchanged.')
