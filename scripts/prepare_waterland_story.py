"""Prepare display assets from run_cpu_001; inference only, no fitting or edits to labels."""
import sys,csv,shutil
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from waterland_data import read_json,write_json,sha256,colorize
from waterland_training import build_unet
import torch
root=Path(__file__).resolve().parents[1];package=root/'data/annotations/narrows_v1';run=root/'data/experiments/waterland/run_cpu_001';target=root/'docs/assets/waterland_run'
manifest=read_json(package/'manifest.json');checkpoint=run/'best_unet.pt'
protected={str(f):sha256(f) for f in [checkpoint,run/'training_log.csv',run/'test_metrics.json',package/'manifest.json',*list((package/'annotations').glob('*.json'))]}
pred_path=run/'R01_train_unet_ids.png'
if not pred_path.exists():
 torch.set_num_threads(4);selected=torch.load(checkpoint,map_location='cpu',weights_only=False);assert selected['selected_epoch']==22
 model=build_unet();model.load_state_dict(selected['state_dict']);model.eval()
 chart=Image.open(package/'regions/R01_train.png').convert('RGB');prediction=np.full((768,768),255,dtype=np.uint8)
 with torch.inference_mode():
  for y in range(0,768,256):
   for x in range(0,768,256):
    a=np.asarray(chart.crop((x,y,x+256,y+256)),dtype=np.float32)/255.
    tensor=torch.from_numpy(np.ascontiguousarray(a.transpose(2,0,1)))[None]
    prediction[y:y+256,x:x+256]=model(tensor).argmax(1)[0].numpy().astype(np.uint8)
 Image.fromarray(prediction).save(pred_path)
 write_json(run/'R01_train_inference.json',{'type':'inference only','checkpoint_sha256':sha256(checkpoint),'selected_epoch':22,'region':'R01_train','role':'training-region example; not independent test evidence','tile_size':256,'stride':256,'postprocessing':'none','symbol_source_pixel':[3515,2485],'symbol_region_pixel':[415,685]})
colorize(Image.open(pred_path)).save(run/'R01_train_unet_prediction.png')
for r in manifest['regions']:
 shutil.copy2(package/r['image'],target/f"{r['id']}_chart.png")
 colorize(Image.open(package/r['mask'])).save(target/f"{r['id']}_labels.png")
shutil.copy2(run/'R01_train_unet_prediction.png',target/'R01_train_unet_prediction.png')
shutil.copy2(root/'data/previews/loc_2004629241_overview.jpg',target/'historical_full_overview.jpg')
logs=list(csv.DictReader((run/'training_log.csv').open()))
data={'source_dimensions':manifest['source_dimensions'],'regions':[{k:r[k] for k in ['id','split','bounds']} for r in manifest['regions']], 'epochs':[{k:float(row[k]) if k!='epoch' else int(row[k]) for k in ['epoch','train_loss','validation_loss']} for row in logs],'selected_epoch':22,'metrics':read_json(run/'test_metrics.json')['metrics'],'palette':{'water':'#4585a8','land':'#d1b171','error':'#ca3c32','correct':'#dde4db','ignore':'#aaaaaa'}}
write_json(target/'story_data.json',data)
(root/'docs/segmentation-data.js').write_text('window.WATERLAND_STORY='+__import__('json').dumps(data)+';\n',encoding='utf-8')
assert all(sha256(f)==h for f,h in protected.items())
print('R01 inference + story assets ready; checkpoint, metrics, logs and manual labels unchanged.')
