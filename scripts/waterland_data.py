"""Shared annotation I/O. No torch dependency; unlabelled is ALWAYS 255."""
import csv, hashlib, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
LABELS = {'water': 0, 'land': 1, 'ignore': 255}

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def write_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')

def sha256(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024), b''): h.update(block)
    return h.hexdigest()

def write_csv(path, rows):
    path=Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def load_rows(package):
    with (Path(package)/'tiles.csv').open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))

def validate_regions(spec):
    regions=spec['regions']; seen=set(); gaps=[]
    for r in regions:
        if r['id'] in seen or r['split'] not in {'train','validation','test'}: raise ValueError('Invalid region id/split')
        seen.add(r['id']); l,t,rr,b=r['bounds']
        if min(l,t)<0 or rr<=l or b<=t: raise ValueError('Invalid bounds')
        if (rr-l)%spec['tile_size'] or (b-t)%spec['tile_size']: raise ValueError('Use whole non-overlapping tiles')
    for i,a in enumerate(regions):
        for b in regions[i+1:]:
            al,at,ar,ab=a['bounds'];bl,bt,br,bb=b['bounds']
            dx=max(al-br,bl-ar,0);dy=max(at-bb,bt-ab,0)
            overlap=min(ar,br)>max(al,bl) and min(ab,bb)>max(at,bt)
            if overlap: raise ValueError(f'Overlapping regions: {a["id"]}, {b["id"]}')
            gap=math.hypot(dx,dy)
            if a['split']!=b['split'] and gap<spec['minimum_split_gap_pixels']: raise ValueError('Insufficient split buffer')
            gaps.append({'a':a['id'],'b':b['id'],'edge_gap_pixels':gap})
    if spec['tile_stride']!=spec['tile_size']: raise ValueError('Pilot tiles must not overlap')
    return gaps

def rasterize_annotation(annotation, expected_size):
    if (annotation['imageWidth'],annotation['imageHeight'])!=tuple(expected_size): raise ValueError('Annotation image size mismatch')
    canvas=Image.new('L', expected_size, 255); draw=ImageDraw.Draw(canvas)
    for shape in annotation.get('shapes',[]):
        shape_type=shape.get('shape_type','polygon')
        if shape_type not in {'polygon','rectangle'}: raise ValueError('Only polygons and rectangles are accepted')
        label=shape['label'].strip().lower()
        if label not in LABELS: raise ValueError(f'Unknown label: {label}')
        points=shape['points']
        if shape_type=='polygon' and len(points)<3: raise ValueError('Polygon needs at least three points')
        if shape_type=='rectangle' and len(points)!=2: raise ValueError('Rectangle needs exactly two points')
        for x,y in points:
            if not np.isfinite([x,y]).all() or not (0<=x<=expected_size[0] and 0<=y<=expected_size[1]): raise ValueError('Polygon outside image')
        if shape_type=='rectangle':
            (x1,y1),(x2,y2)=points
            draw.rectangle((min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2)),fill=LABELS[label])
        else:
            draw.polygon([tuple(p) for p in points], fill=LABELS[label])
    return canvas

def colorize(mask):
    mask=np.asarray(mask); rgb=np.full((*mask.shape,3),170,dtype=np.uint8)
    rgb[mask==0]=(69,133,168);rgb[mask==1]=(209,177,113)
    return Image.fromarray(rgb)

def confusion_matrix(target, pred):
    target=np.asarray(target);pred=np.asarray(pred)
    valid=target!=255
    if not np.isin(target,[0,1,255]).all() or not np.isin(pred[valid],[0,1]).all(): raise ValueError('Invalid label/prediction')
    return np.bincount((target[valid].astype(int)*2+pred[valid].astype(int)), minlength=4).reshape(2,2)

def iou_from_confusion(cm):
    cm=np.asarray(cm); union=cm.sum(0)+cm.sum(1)-np.diag(cm)
    values=[float(cm[i,i]/union[i]) if union[i] else None for i in range(2)]
    present=[v for v in values if v is not None]
    return {'water':values[0],'land':values[1],'mean':float(np.mean(present)) if present else None,'valid_pixels':int(cm.sum()),'confusion_matrix':cm.tolist()}

def audit_package(package):
    package=Path(package);spec=read_json(package/'regions.json');validate_regions(spec)
    manifest=read_json(package/'manifest.json');summary={};issues=[]
    if [(r['id'],r['split'],r['bounds']) for r in manifest['regions']]!=[(r['id'],r['split'],r['bounds']) for r in spec['regions']]:issues.append('Frozen region assignments differ from manifest')
    for split in ('train','validation','test'):
        summary[split]={'regions':0,'tiles':0,'water':0,'land':0,'ignore':0,'unreviewed':[]}
    for r in manifest['regions']:
        split=r['split'];summary[split]['regions']+=1
        annotation_path=package/r['annotation'];annotation=read_json(annotation_path)
        expected_image=(package/r['image']).resolve()
        if (annotation_path.parent/annotation['imagePath']).resolve()!=expected_image:issues.append(f'{r["id"]}: annotation points to a different image')
        if not annotation.get('flags',{}).get('reviewed',False):summary[split]['unreviewed'].append(r['id'])
        if sha256(annotation_path)!=r['annotation_sha256']:issues.append(f'{r["id"]}: JSON changed; run conversion again')
        a=np.array(Image.open(package/r['mask']))
        if sha256(package/r['mask'])!=r['mask_sha256']:issues.append(f'{r["id"]}: regional mask hash mismatch')
        if sha256(package/r['image'])!=r['image_sha256']:issues.append(f'{r["id"]}: regional image hash mismatch')
        if set(np.unique(a))-{0,1,255}:issues.append(f'{r["id"]}: invalid mask values')
        for label,name in [(0,'water'),(1,'land'),(255,'ignore')]:summary[split][name]+=int((a==label).sum())
    rows=load_rows(package)
    for row in rows:
        summary[row['split']]['tiles']+=1
        with Image.open(package/row['image']) as im, Image.open(package/row['mask']) as mask:
            if im.size!=mask.size or im.size!=(spec['tile_size'],)*2:issues.append(f'{row["tile_id"]}: size mismatch')
            if sha256(package/row['image'])!=row.get('image_sha256'):issues.append(f'{row["tile_id"]}: image hash mismatch')
            region=next(r for r in manifest['regions'] if r['id']==row['region_id'])
            if row['split']!=region['split']:issues.append(f'{row["tile_id"]}: split differs from parent region')
            with Image.open(package/region['mask']) as rm:
                x,y=int(row['region_x']),int(row['region_y']);expected=np.array(rm.crop((x,y,x+spec['tile_size'],y+spec['tile_size'])))
                if not np.array_equal(np.array(mask),expected):issues.append(f'{row["tile_id"]}: stale tile mask')
            if sha256(package/row['mask'])!=row['mask_sha256']:issues.append(f'{row["tile_id"]}: mask hash mismatch')
    for split,s in summary.items():
        if s['unreviewed']:issues.append(f'{split}: region review is incomplete')
        if not s['water'] or not s['land']:issues.append(f'{split}: both manually labelled classes are required')
    return {'ready':not issues,'splits':summary,'issues':issues,'note':'Tile count is not the number of independent spatial samples.'}

def export_masks_and_tiles(package, review_ids=()):
    package=Path(package);spec=read_json(package/'regions.json');gaps=validate_regions(spec);rows=[];regions=[]
    if (package/'manifest.json').exists():
        old=read_json(package/'manifest.json')
        if [(r['id'],r['split'],r['bounds']) for r in old.get('regions',[])]!=[(r['id'],r['split'],r['bounds']) for r in spec['regions']]:raise ValueError('Frozen split changed; create a new package version')
    known={r['id'] for r in spec['regions']}
    if set(review_ids)-known: raise ValueError('Unknown review id')
    for r in spec['regions']:
        rid=r['id'];region=package/'regions'/f'{rid}.png';annotation_path=package/'annotations'/f'{rid}.json'
        with Image.open(region) as im: rgb=im.convert('RGB');size=rgb.size
        annotation=read_json(annotation_path)
        if (annotation_path.parent/annotation['imagePath']).resolve()!=region.resolve(): raise ValueError('Annotation references a different image')
        if rid in review_ids:
            if not annotation['shapes']:raise ValueError('Cannot mark an empty annotation as reviewed')
            annotation.setdefault('flags',{})['reviewed']=True;write_json(annotation_path,annotation)
        mask=rasterize_annotation(annotation,size);mask_path=package/'masks'/f'{rid}.png';mask_path.parent.mkdir(exist_ok=True);mask.save(mask_path)
        reg={**r,'image':f'regions/{rid}.png','mask':f'masks/{rid}.png','annotation':f'annotations/{rid}.json','width':size[0],'height':size[1],'image_sha256':sha256(region),'annotation_sha256':sha256(annotation_path),'mask_sha256':sha256(mask_path),'reviewed':bool(annotation.get('flags',{}).get('reviewed',False))};regions.append(reg)
        for y in range(0,size[1],spec['tile_size']):
            for x in range(0,size[0],spec['tile_size']):
                tid=f'{rid}_x{x:04d}_y{y:04d}';box=(x,y,x+spec['tile_size'],y+spec['tile_size']);ip=package/'tiles/images'/f'{tid}.png';mp=package/'tiles/masks'/f'{tid}.png';ip.parent.mkdir(parents=True,exist_ok=True);mp.parent.mkdir(parents=True,exist_ok=True)
                rgb.crop(box).save(ip);tile_mask=mask.crop(box);tile_mask.save(mp);arr=np.array(tile_mask)
                rows.append({'tile_id':tid,'region_id':rid,'split':r['split'],'image':ip.relative_to(package).as_posix(),'mask':mp.relative_to(package).as_posix(),'region_x':x,'region_y':y,'raw_left':r['bounds'][0]+x,'raw_top':r['bounds'][1]+y,'raw_right':r['bounds'][0]+box[2],'raw_bottom':r['bounds'][1]+box[3],'width':spec['tile_size'],'height':spec['tile_size'],'water_pixels':int((arr==0).sum()),'land_pixels':int((arr==1).sum()),'ignore_pixels':int((arr==255).sum()),'image_sha256':sha256(ip),'mask_sha256':sha256(mp)})
    previous=read_json(package/'manifest.json') if (package/'manifest.json').exists() else {}
    write_json(package/'manifest.json',{**previous,'package_id':spec['package_id'],'source':spec['source'],'source_coordinate_convention':spec['coordinate_convention'],'labels':LABELS,'tile_size':spec['tile_size'],'split_gap_checks':gaps,'regions':regions,'independent_region_counts':{split:sum(r['split']==split for r in regions) for split in ['train','validation','test']},'training_status':'not_run','annotation_status':'reviewed' if all(r['reviewed'] for r in regions) else 'manual review required'})
    write_csv(package/'tiles.csv',rows);write_json(package/'readiness.json',audit_package(package))
    return rows
