"""Build the fixed original-pixel annotation pilot; never overwrite annotation sources."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw
from waterland_data import read_json,write_json,validate_regions,sha256,export_masks_and_tiles

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--package',default='data/annotations/narrows_v1');args=parser.parse_args();package=Path(args.package);root=Path(__file__).resolve().parents[1];spec=read_json(package/'regions.json');validate_regions(spec)
    # Refuse split changes once a package has been generated.
    existing=read_json(package/'manifest.json') if (package/'manifest.json').exists() else None
    if existing and [(r['id'],r['split'],r['bounds']) for r in existing['regions']]!=[(r['id'],r['split'],r['bounds']) for r in spec['regions']]:raise ValueError('Frozen split changed; create a new package version')
    Image.MAX_IMAGE_PIXELS=None;source=root/spec['source']['path'];image=Image.open(source);source_size=image.size
    for folder in ['regions','annotations','masks']: (package/folder).mkdir(parents=True,exist_ok=True)
    for r in spec['regions']:
        if r['bounds'][2]>source_size[0] or r['bounds'][3]>source_size[1]: raise ValueError('Crop outside source')
        ip=package/'regions'/f'{r["id"]}.png';ap=package/'annotations'/f'{r["id"]}.json'
        if not ip.exists():image.crop(r['bounds']).convert('RGB').save(ip)
        if not ap.exists():write_json(ap,{'version':'5.0.0','flags':{'reviewed':False},'shapes':[],'imagePath':f'../regions/{r["id"]}.png','imageData':None,'imageWidth':r['bounds'][2]-r['bounds'][0],'imageHeight':r['bounds'][3]-r['bounds'][1]})
    overview=image.copy();overview.thumbnail((1800,1500));overview=overview.convert('RGB');draw=ImageDraw.Draw(overview);sx=overview.width/source_size[0];sy=overview.height/source_size[1];colors={'train':'#e45d32','validation':'#348d79','test':'#795bb7'}
    for r in spec['regions']:
        l,t,rr,b=r['bounds'];box=(l*sx,t*sy,rr*sx,b*sy);draw.rectangle(box,outline=colors[r['split']],width=4);draw.text((l*sx,t*sy-16),r['id'],fill=colors[r['split']])
    overview.save(package/'region_overview.png')
    montage=Image.new('RGB',(1024,1080),'#f4f2e9');d=ImageDraw.Draw(montage)
    for i,r in enumerate(spec['regions']):
        im=Image.open(package/'regions'/f'{r["id"]}.png');im.thumbnail((500,500));x=(i%2)*512;y=(i//2)*540;montage.paste(im,(x,y+30));d.text((x+8,y+8),r['id']+' '+str(r['bounds']),fill='black')
    montage.save(package/'region_contact_sheet.png')
    if not existing:write_json(package/'manifest.json',{'source_dimensions':list(source_size),'source_sha256':sha256(source),'prepared_date':'2026-11-29'})
    rows=export_masks_and_tiles(package);print(f'Prepared {len(spec["regions"])} regions, {len(rows)} tiles. No human labels or training generated.')
if __name__=='__main__':main()
