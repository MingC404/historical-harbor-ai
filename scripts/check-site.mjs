import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../docs');
const requireFile=p=>{if(!fs.existsSync(path.join(root,p)))throw Error(`Missing site file: ${p}`);};
['index.html','styles.css','app.js','content.js','site-data.js','unet-results.js','favicon.svg','.nojekyll'].forEach(requireFile);
for(const file of ['app.js','content.js','site-data.js','unet-results.js'])new vm.Script(fs.readFileSync(path.join(root,file),'utf8'),{filename:file});
const context={window:{}};vm.runInNewContext(fs.readFileSync(path.join(root,'content.js'),'utf8'),context);vm.runInNewContext(fs.readFileSync(path.join(root,'site-data.js'),'utf8'),context);
vm.runInNewContext(fs.readFileSync(path.join(root,'unet-results.js'),'utf8'),context);
requireFile('assets/clipseg_zeroshot_001/prediction.png');
vm.runInNewContext(fs.readFileSync(path.join(root,'clipseg-results.js'),'utf8'),context);
const C=context.window.HARBOR_CONTENT,D=context.window.HARBOR_DATA;
if(C.chapters.length!==12||D.points.length!==4)throw Error('Expected cover and eleven numbered chapters and four existing correspondences');
for(const p of D.points){if(!p.sourcePixel?.length||!p.target?.length)throw Error(`Missing coordinates: ${p.id}`);for(const a of [p.historical,p.modern]){requireFile(a.src);if(a.x<0||a.x>100||a.y<0||a.y>100)throw Error(`Invalid display marker: ${p.id}`);}}
for(const a of Object.values(C.assets))requireFile(a.src);
for(const m of C.modelMetrics){if(m.status==='pending'&&m.value!=='xxxxx')throw Error('Pending U-Net metrics must remain xxxxx');if(m.status==='available'&&(!Number.isFinite(Number(m.value))||Number(m.value)<0||Number(m.value)>1))throw Error('Available IoU must be a real value from zero to one');}
for(const key of ['nova','registered','labels','prediction','colab','fortPosition','boundaries','measurements','uncertainty']){if(!['pending','available'].includes(C.results[key].status))throw Error(`Invalid result status ${key}`);}
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');if(/(?:src|href)="\//.test(html))throw Error('Root-relative assets break GitHub Pages project URLs');
console.log('PASS: JS syntax, cover and eleven numbered chapters, four original point records, all current assets, marker bounds, pending model metrics, and relative GitHub Pages entry paths.');

requireFile('assets/modern-harbor-overview.json');
if(Object.keys(C.unetResults).length!==3||C.sourceGroups.length<7)throw Error('Missing U-Net result interfaces or final source groups');
if(D.folds.length!==4||D.fortPredictions.length!==5)throw Error('Expected all four folds and all-five fort predictions');
for(const r of Object.values(C.unetResults)){if(r.status!=='available')continue;if(r.src)requireFile(r.src);for(const k of ['manual','prediction','errorMap'])if(r[k]?.src)requireFile(r[k].src);}
if(C.modelInput?.src)requireFile(C.modelInput.src);
console.log('PASS: final source groups, modern overview provenance, U-Net result interfaces and full existing fold/prediction rows.');

for(const file of ['segmentation-data.js','segmentation.js']){requireFile(file);new vm.Script(fs.readFileSync(path.join(root,file),'utf8'),{filename:file});}
vm.runInNewContext(fs.readFileSync(path.join(root,'segmentation-data.js'),'utf8'),context);
const S=context.window.WATERLAND_STORY;
if(S.epochs.length!==25||S.selected_epoch!==22||S.regions.map(r=>r.split).join(',')!=='train,train,validation,test')throw Error('Changed experiment history or spatial roles');
for(const r of S.regions){requireFile('assets/waterland_run/'+r.id+'_chart.png');requireFile('assets/waterland_run/'+r.id+'_labels.png');}
requireFile('assets/waterland_run/R01_train_unet_prediction.png');requireFile('assets/waterland_run/historical_full_overview.jpg');
console.log('PASS: segmentation module, 25 real epochs, epoch-22 selection, fixed four-region roles and display assets.');

requireFile('region-map-data.js');new vm.Script(fs.readFileSync(path.join(root,'region-map-data.js'),'utf8'));
vm.runInNewContext(fs.readFileSync(path.join(root,'region-map-data.js'),'utf8'),context);
const M=context.window.WATERLAND_MAP;
requireFile('assets/waterland_run/'+M.base_image);
for(const r of M.regions){requireFile('assets/waterland_run/'+r.overlay);const original=S.regions.find(x=>x.id===r.id);if(JSON.stringify(r.bounds)!==JSON.stringify(original.bounds)||r.split!==original.split)throw Error('Incorrect manual-mask placement');}
console.log('PASS: LOC manual-mask map assets and exact fixed-region placement.');

const expectedChapters=['fort','worlds','ground','method','align','areas','learning','predictions','performance','clipseg','change','sources'];
if(C.chapters.map(c=>c.id).join(',')!==expectedChapters.join(','))throw Error('Incorrect chapter metadata order');
let rendered='';const mainNode={set innerHTML(value){rendered=value;},insertAdjacentHTML(_where,value){rendered+=value;}};
context.document={querySelector:selector=>selector==='#main'?mainNode:{replaceChildren(){}}};
context.window.HarborMotion={cover:()=>'<div class="cover-motion"></div>'};
context.window.iouExplanation=()=>'<div class="iou-explanation">Intersection / union</div>';
context.window.renderHarborStory({C,D,esc:String,image:a=>`<img src="${a.src}">`,pending:()=>'',methods:s=>s,section:(id,v,s)=>`<section id="${id}">${v}${s}</section>`,step:(key,title,body)=>`<article>${title}${body}</article>`});
const actualChapters=[...rendered.matchAll(/<section id="([^"]+)"/g)].map(m=>m[1]);
if(actualChapters.join(',')!==expectedChapters.join(','))throw Error('Incorrect rendered chapter structure');
if(/data-model=|data-point=|data-equation-point=/.test(rendered))throw Error('Scroll-duplicate controls remain');
console.log('PASS: cover and eleven rendered content chapters in order, final scrolly sources chapter, no duplicate state controls.');

for(const file of ['alignment-data.js','learning-methods.js','story-motion.js']){requireFile(file);new vm.Script(fs.readFileSync(path.join(root,file),'utf8'),{filename:file});}
vm.runInNewContext(fs.readFileSync(path.join(root,'alignment-data.js'),'utf8'),context);
if(context.window.HARBOR_OLS.length!==4||context.window.HARBOR_OLS.some(r=>r.use!=='training_residual_not_validation'))throw Error('Missing saved OLS residuals');
requireFile('assets/all4-training-residuals.csv');
console.log('PASS: actual OLS residual records and illustration module syntax.');
