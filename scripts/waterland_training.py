"""Colab training and evaluation. Import is safe; training needs an explicit call.
No annotations or metrics are fabricated. No test data is used for model selection.
"""
import random, time, platform, importlib.metadata
from pathlib import Path
import numpy as np
from PIL import Image
from waterland_data import (audit_package,read_json,write_json,write_csv,load_rows,sha256,confusion_matrix,iou_from_confusion,colorize)

def require_ready(package):
    report=audit_package(package)
    if not report['ready']:raise RuntimeError('ANNOTATIONS NOT READY: '+ '; '.join(report['issues'])+'. Draw and review manual polygons, then convert again. No training or metrics generated.')
    return report

def build_unet():
    """Small 3-level U-Net, 16 base channels, two class logits."""
    import torch
    from torch import nn
    def block(a,b):
        return nn.Sequential(nn.Conv2d(a,b,3,padding=1,bias=False),nn.GroupNorm(4,b),nn.ReLU(inplace=True),nn.Conv2d(b,b,3,padding=1,bias=False),nn.GroupNorm(4,b),nn.ReLU(inplace=True))
    class SmallUNet(nn.Module):
        def __init__(self):
            super().__init__();self.pool=nn.MaxPool2d(2);self.e1=block(3,16);self.e2=block(16,32);self.e3=block(32,64);self.bottom=block(64,128)
            self.up3=nn.ConvTranspose2d(128,64,2,stride=2);self.d3=block(128,64);self.up2=nn.ConvTranspose2d(64,32,2,stride=2);self.d2=block(64,32);self.up1=nn.ConvTranspose2d(32,16,2,stride=2);self.d1=block(32,16);self.out=nn.Conv2d(16,2,1)
        def forward(self,x):
            if x.shape[-2]%8 or x.shape[-1]%8:raise ValueError('U-Net input sizes must be divisible by 8')
            a=self.e1(x);b=self.e2(self.pool(a));c=self.e3(self.pool(b));z=self.bottom(self.pool(c));z=self.d3(torch.cat([self.up3(z),c],dim=1));z=self.d2(torch.cat([self.up2(z),b],dim=1));z=self.d1(torch.cat([self.up1(z),a],dim=1));return self.out(z)
    return SmallUNet()

class TileDataset:
    def __init__(self,package,split,augment=False,size=256,include_unlabelled=False):
        self.package=Path(package);self.augment=augment;self.size=size
        self.rows=[r for r in load_rows(package) if r['split']==split and (include_unlabelled or int(r['water_pixels'])+int(r['land_pixels'])>0)]
    def __len__(self):return len(self.rows)
    def __getitem__(self,index):
        import torch
        row=self.rows[index];im=Image.open(self.package/row['image']).convert('RGB');mask=Image.open(self.package/row['mask']).convert('L')
        if im.size!=(self.size,self.size):
            im=im.resize((self.size,self.size),Image.Resampling.BILINEAR)
            mask=mask.resize((self.size,self.size),Image.Resampling.NEAREST)
        x=np.asarray(im,dtype=np.float32)/255.;y=np.asarray(mask,dtype=np.int64)
        if self.augment:
            # Geometry is sampled once, applied to image AND labels.
            k=random.randrange(4);x=np.rot90(x,k);y=np.rot90(y,k)
            if random.random()<.5:x=np.flip(x,1);y=np.flip(y,1)
            if random.random()<.5:x=np.flip(x,0);y=np.flip(y,0)
        return torch.from_numpy(np.ascontiguousarray(x.transpose(2,0,1))),torch.from_numpy(np.ascontiguousarray(y))

def run_epoch(model,loader,device,optimizer=None):
    import torch
    import torch.nn.functional as F
    training=optimizer is not None;model.train(training);cm=np.zeros((2,2),dtype=np.int64);loss_sum=0.;valid_count=0
    with torch.set_grad_enabled(training):
        for x,y in loader:
            x=x.to(device);y=y.to(device);n=int((y!=255).sum().item())
            if not n:continue
            logits=model(x);total=F.cross_entropy(logits,y,ignore_index=255,reduction='sum');loss=total/n
            if training:optimizer.zero_grad(set_to_none=True);loss.backward();optimizer.step()
            loss_sum+=float(total.detach().item());valid_count+=n
            cm+=confusion_matrix(y.cpu().numpy(),logits.detach().argmax(1).cpu().numpy())
    return {'loss':loss_sum/valid_count if valid_count else None,**iou_from_confusion(cm)}

def fit_baseline(package,out,seed=42,max_pixels=100000):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    rng=np.random.default_rng(seed);train=[r for r in load_rows(package) if r['split']=='train'];xs=[];ys=[]
    # Only training pixels fit the scaler and classifier. Equal cap per training region.
    for rid in sorted({r['region_id'] for r in train}):
        rx=[];ry=[]
        for row in [r for r in train if r['region_id']==rid]:
            x=np.asarray(Image.open(Path(package)/row['image']).convert('RGB'),dtype=np.float32).reshape(-1,3)/255.
            y=np.asarray(Image.open(Path(package)/row['mask'])).reshape(-1);valid=y!=255
            rx.append(x[valid]);ry.append(y[valid])
        x=np.concatenate(rx);y=np.concatenate(ry);limit=max_pixels//len({r['region_id'] for r in train});idx=rng.choice(len(y),min(len(y),limit),replace=False);xs.append(x[idx]);ys.append(y[idx])
    x=np.concatenate(xs);y=np.concatenate(ys)
    if len(np.unique(y))<2:raise ValueError('Baseline sample lacks both classes; add labelled training pixels')
    best=None;trials=[]
    for c in [.1,1.,10.]:
        model=make_pipeline(StandardScaler(),LogisticRegression(C=c,class_weight='balanced',max_iter=300,random_state=seed));model.fit(x,y)
        for threshold in [.35,.5,.65]:
            cm=np.zeros((2,2),dtype=np.int64)
            for row in [r for r in load_rows(package) if r['split']=='validation']:
                im=np.asarray(Image.open(Path(package)/row['image']).convert('RGB'),dtype=np.float32);target=np.asarray(Image.open(Path(package)/row['mask']));prob=model.predict_proba(im.reshape(-1,3)/255.)[:,1].reshape(target.shape);cm+=confusion_matrix(target,(prob>=threshold).astype(np.uint8))
            score=iou_from_confusion(cm);trials.append({'C':c,'threshold':threshold,'validation_mean_iou':score['mean']})
            if best is None or score['mean']>best['score']:best={'model':model,'C':c,'threshold':threshold,'score':score['mean']}
    import joblib
    joblib.dump({'model':best['model'],'threshold':best['threshold']},Path(out)/'baseline.joblib')
    write_json(Path(out)/'baseline_selection.json',{'method':'Train-fitted RGB logistic regression; validation selects C and threshold','selection_split':'validation','C':best['C'],'threshold':best['threshold'],'sampled_training_pixels':len(y),'trials':trials})
    return best

def export_test_results(model,baseline,package,out,device):
    """Called once AFTER both model selections. Writes native-region predictions/errors."""
    import torch
    package=Path(package);out=Path(out);manifest=read_json(package/'manifest.json');rows=[r for r in load_rows(package) if r['split']=='test'];regions={r['id']:r for r in manifest['regions'] if r['split']=='test'}
    canvases={method:{rid:np.full((r['height'],r['width']),255,dtype=np.uint8) for rid,r in regions.items()} for method in ['baseline','unet']};model.eval()
    with torch.no_grad():
        for row in rows:
            im=np.asarray(Image.open(package/row['image']).convert('RGB'),dtype=np.float32)/255.
            tensor=torch.from_numpy(np.ascontiguousarray(im.transpose(2,0,1)))[None].to(device)
            unet=model(tensor).argmax(1)[0].cpu().numpy().astype(np.uint8)
            base=(baseline['model'].predict_proba(im.reshape(-1,3))[:,1].reshape(im.shape[:2])>=baseline['threshold']).astype(np.uint8)
            x,y=int(row['region_x']),int(row['region_y']);h,w=unet.shape;rid=row['region_id']
            for name,pred in [('baseline',base),('unet',unet)]:canvases[name][rid][y:y+h,x:x+w]=pred
    totals={name:np.zeros((2,2),dtype=np.int64) for name in canvases};records=[]
    for rid,r in regions.items():
        target=np.asarray(Image.open(package/r['mask']));Image.open(package/r['image']).save(out/f'{rid}_chart.png');Image.fromarray(target).save(out/f'{rid}_labels_ids.png');colorize(target).save(out/f'{rid}_labels.png')
        for name in canvases:
            pred=canvases[name][rid]
            if (pred==255).any():raise ValueError('Test prediction has missing tiles')
            cm=confusion_matrix(target,pred);totals[name]+=cm;records.append({'region_id':rid,'method':name,**iou_from_confusion(cm)})
            Image.fromarray(pred).save(out/f'{rid}_{name}_ids.png');colorize(pred).save(out/f'{rid}_{name}_prediction.png')
            errors=np.where(target==255,255,(pred!=target).astype(np.uint8)).astype(np.uint8);Image.fromarray(errors).save(out/f'{rid}_{name}_errors_ids.png')
            viz=np.full((*target.shape,3),170,dtype=np.uint8);viz[(target!=255)&(pred==target)]=(221,228,219);viz[(target!=255)&(pred!=target)]=(202,60,50);Image.fromarray(viz).save(out/f'{rid}_{name}_errors.png')
    metrics={name:iou_from_confusion(cm) for name,cm in totals.items()}
    write_json(out/'test_metrics.json',{'status':'completed','selection':'Validation only; test evaluated after selection','ignore_label':255,'aggregation':'Pooled native test-region pixels; not mean of tile IoUs','metrics':metrics,'regions':records,'error_map_key':{'red':'incorrect labelled pixel','light':'correct labelled pixel','grey':'ignore, not evaluated'},'uncertainty':'Small same-chart spatial holdout. No generalization or registration-accuracy claim.'})
    return metrics,next(iter(regions))

def train_run(package,out,epochs=25,batch_size=4,lr=1e-3,seed=42,device_name="auto",on_first_epoch=None,epoch_budget_seconds=None):
    if epochs<1 or batch_size<1:raise ValueError('epochs and batch_size must be positive')
    report=require_ready(package) # Stops BEFORE importing torch, creating output dirs or fitting.
    import torch
    from torch.utils.data import DataLoader
    import matplotlib.pyplot as plt
    out=Path(out)
    if out.exists() and any(out.iterdir()):raise ValueError('Use a new run directory; existing results are never overwritten')
    out.mkdir(parents=True,exist_ok=True);random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    if torch.cuda.is_available():torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark=False;torch.backends.cudnn.deterministic=True
    if device_name not in {'auto','cpu','cuda'}:raise ValueError('device_name must be auto, cpu or cuda')
    device=torch.device(('cuda' if torch.cuda.is_available() else 'cpu') if device_name=='auto' else device_name)
    config={'epochs':epochs,'batch_size':batch_size,'lr':lr,'seed':seed,'ignore_index':255,'tile_size':256,'base_channels':16,'augmentation':'Training only: synchronized flips and 90-degree rotations','loss':'Unweighted cross entropy over labelled pixels only','checkpoint_selection':'maximum validation mean IoU; ties use lower validation loss','test_policy':'Test not used for tuning or checkpoint selection','manifest_sha256':sha256(Path(package)/'manifest.json'),'regions_spec_sha256':sha256(Path(package)/'regions.json'),'readiness':report,'device':str(device),'versions':{name:importlib.metadata.version(name) for name in ['torch','numpy','Pillow','scikit-learn','matplotlib']},'python':platform.python_version(),'training_script_sha256':sha256(__file__),'data_script_sha256':sha256(Path(__file__).with_name('waterland_data.py'))};write_json(out/'run_config.json',config)
    config['num_workers']=0
    config['model']={'architecture':'SmallUNet','input_channels':3,'classes':2,'encoder_channels':[16,32,64],'bottleneck_channels':128,'decoder_channels':[64,32,16],'levels':3,'normalization':'GroupNorm(4)','activation':'ReLU','upsampling':'ConvTranspose2d','input_size':[256,256]}
    write_json(out/'run_config.json',config)
    baseline_start=time.perf_counter();baseline=fit_baseline(package,out,seed);baseline_seconds=time.perf_counter()-baseline_start
    train=DataLoader(TileDataset(package,'train',augment=True),batch_size=batch_size,shuffle=True,num_workers=0)
    val=DataLoader(TileDataset(package,'validation'),batch_size=batch_size,shuffle=False,num_workers=0)
    model=build_unet().to(device);optimizer=torch.optim.Adam(model.parameters(),lr=lr);logs=[];best=(-1.,float('-inf'));selected_epoch=None
    config['model']['parameters']=sum(p.numel() for p in model.parameters());config['torch_num_threads']=torch.get_num_threads()
    write_json(out/'run_config.json',config)
    planned_epochs=epochs
    for epoch in range(1,epochs+1):
        if epoch>planned_epochs:break
        start=time.perf_counter();tr=run_epoch(model,train,device,optimizer);va=run_epoch(model,val,device)
        if tr['loss'] is None or va['mean'] is None:raise ValueError('No evaluable training/validation labels')
        logs.append({'epoch':epoch,'train_loss':tr['loss'],'validation_loss':va['loss'],'validation_water_iou':va['water'],'validation_land_iou':va['land'],'validation_mean_iou':va['mean'],'seconds':time.perf_counter()-start});write_csv(out/'training_log.csv',logs)
        if epoch==1 and epoch_budget_seconds is not None:
            seconds=logs[-1]['seconds']
            planned_epochs=min(epochs,max(1,int(epoch_budget_seconds/seconds)))
            config['requested_epochs']=epochs;config['epochs']=planned_epochs
            config['epoch_budget_decision']={'budget_seconds':epoch_budget_seconds,'first_epoch_seconds':seconds,'estimated_requested_seconds':seconds*epochs,'selected_epochs':planned_epochs,'reason':'Keep 25 epochs if estimated train+validation time is at most 30 minutes; otherwise use the number fitting that budget. Decision made before test evaluation.'}
            write_json(out/'run_config.json',config)
            print(f'Automatic time budget: {planned_epochs}/{epochs} epochs selected before test evaluation.',flush=True)
        rank=(va['mean'],-va['loss'])
        if rank>best:
            best=rank;selected_epoch=epoch;torch.save({'state_dict':model.state_dict(),'config':config,'selected_epoch':epoch,'validation':va},out/'best_unet.pt')
        print(f'Epoch {epoch}: train loss {tr["loss"]:.4f}; val loss {va["loss"]:.4f}; val mIoU {va["mean"]:.4f}')
        if epoch==1:
            seconds=logs[-1]['seconds']
            timing={'device':str(device),'first_epoch_train_validation_seconds':seconds,'planned_epochs':planned_epochs,'estimated_all_epochs_seconds':seconds*planned_epochs,'estimated_remaining_epochs_seconds':seconds*(planned_epochs-1),'baseline_seconds':baseline_seconds,'note':'Estimate from first train+validation epoch; excludes setup, checkpoint I/O, final test/export and user pause. Later epochs can differ. No test metrics used.'}
            write_json(out/'timing_estimate.json',timing)
            print(f'First epoch (train + validation): {seconds:.1f}s; {planned_epochs} epochs estimated {seconds*planned_epochs/60:.1f} min; remaining {seconds*(planned_epochs-1)/60:.1f} min. Excludes final test/export.',flush=True)
            if on_first_epoch is not None and not on_first_epoch(timing):
                print('Stopped after epoch 1. Checkpoint/logs saved; test not evaluated.');return None
    selected=torch.load(out/'best_unet.pt',map_location=device,weights_only=False);model.load_state_dict(selected['state_dict'])
    # Only our own checkpoint is loaded. No external/untrusted pickle is read.
    write_json(out/'checkpoint_selection.json',{'selected_epoch':selected_epoch,'validation':selected['validation'],'rule':config['checkpoint_selection']})
    fig,ax=plt.subplots(figsize=(6,3.5));ax.plot([r['epoch'] for r in logs],[r['train_loss'] for r in logs],label='Training');ax.plot([r['epoch'] for r in logs],[r['validation_loss'] for r in logs],label='Validation');ax.set(xlabel='Epoch',ylabel='Cross-entropy loss');ax.legend();fig.tight_layout();fig.savefig(out/'loss_curves.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,3.5));ax.plot([r['epoch'] for r in logs],[r['validation_mean_iou'] for r in logs]);ax.set(xlabel='Epoch',ylabel='Validation mean IoU',ylim=(0,1));fig.tight_layout();fig.savefig(out/'validation_iou.png',dpi=160);plt.close(fig)
    metrics,test_region=export_test_results(model,baseline,package,out,device)
    web={'loss':{'title':'Training / validation loss curves','status':'available','src':'assets/waterland_run/loss_curves.png','alt':'Actual training and validation loss by epoch','caption':f'Validation-selected checkpoint: epoch {selected_epoch}'},'iou':{'title':'Baseline vs U-Net','status':'available','rows':[{'method':name,'water':m['water'],'land':m['land'],'mean':m['mean']} for name,m in metrics.items()],'caption':'Same held-out test regions; 255 ignored; IoU in [0,1].'},'test':{'title':'Test-region labels, prediction and errors','status':'available','manual':{'src':f'assets/waterland_run/{test_region}_labels.png','alt':'Manual labels'},'prediction':{'src':f'assets/waterland_run/{test_region}_unet_prediction.png','alt':'U-Net test prediction'},'errorMap':{'src':f'assets/waterland_run/{test_region}_unet_errors.png','alt':'Red: incorrect. Light: correct. Grey: ignored.'},'caption':'Same test-region geometry. Red incorrect; light correct; grey ignore.'}}
    write_json(out/'web_handoff.json',web);write_json(out/'completed.json',{'status':'completed','selected_epoch':selected_epoch,'test_evaluated_after_selection':True,'not_registration_accuracy':True});print('Complete. Keep test results separate from future tuning.');return metrics

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--package',default='data/annotations/narrows_v1');parser.add_argument('--output',default='data/experiments/waterland/run_001');parser.add_argument('--epochs',type=int,default=25);parser.add_argument('--train',action='store_true',help='Explicitly opt in to training after manual labels are ready');a=parser.parse_args()
    if not a.train:print(audit_package(a.package));print('Preparation only. Add --train after manual review to start.')
    else:train_run(a.package,a.output,epochs=a.epochs)
