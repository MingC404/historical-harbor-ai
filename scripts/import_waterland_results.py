"""Import only completed, real experiment exports into existing webpage result slots."""
import argparse,shutil,json
from pathlib import Path
from waterland_data import read_json
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--site',default='docs');a=p.parse_args();run=Path(a.run);site=Path(a.site)
    completed=read_json(run/'completed.json');metrics=read_json(run/'test_metrics.json');handoff=read_json(run/'web_handoff.json')
    if completed.get('status')!='completed' or metrics.get('status')!='completed':raise ValueError('A completed real evaluation is required')
    for name,m in metrics['metrics'].items():
        if m['valid_pixels']<=0 or any(m[k] is None or not 0<=m[k]<=1 for k in ['water','land','mean']):raise ValueError('Missing/invalid real scores')
    if any(v.get('status')!='available' for v in handoff.values()):raise ValueError('Incomplete handoff')
    target=site/'assets/waterland_run'
    if target.exists() and any(target.iterdir()):raise ValueError('Existing web run would be overwritten; archive it or choose another site folder')
    target.mkdir(parents=True,exist_ok=True)
    for f in run.glob('*'):
        if f.suffix.lower() in {'.png','.csv','.json'}:shutil.copy2(f,target/f.name)
    unet=metrics['metrics']['unet'];cards=[{'label':label,'status':'available','value':round(unet[key],4)} for key,label in [('water','Water IoU'),('land','Land IoU'),('mean','Mean IoU')]]
    text='/* Real results imported from a completed experiment. No training runs in the browser. */\nwindow.HARBOR_CONTENT.unetResults='+json.dumps(handoff)+';\nwindow.HARBOR_CONTENT.modelMetrics='+json.dumps(cards)+';\n'
    rid=next(r['region_id'] for r in metrics['regions'] if r['method']=='unet')
    for key,suffix,title in [('labels','labels','Reviewed manual labels'),('prediction','unet_prediction','U-Net prediction'),('colab','loss_curves','Local CPU training results')]:
        filename='loss_curves.png' if key=='colab' else f'{rid}_{suffix}.png'
        text+='window.HARBOR_CONTENT.results.'+key+'='+json.dumps({'status':'available','title':title,'description':'Completed local CPU experiment; fixed independent test region.','src':'assets/waterland_run/'+filename,'alt':title,'value':'available'})+';\n'
    text+='window.HARBOR_CONTENT.modelInput='+json.dumps({'src':f'assets/waterland_run/{rid}_chart.png','alt':f'Original chart crop: held-out test region {rid}'})+';\n'
    (site/'unet-results.js').write_text(text,encoding='utf-8');print('Imported actual figures/metrics. Review narrative and spatial extent captions before presentation.')
