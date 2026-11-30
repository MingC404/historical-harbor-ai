import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../docs');
const requireFile=p=>{if(!fs.existsSync(path.join(root,p)))throw Error(`Missing site file: ${p}`);};
['index.html','styles.css','app.js','content.js','site-data.js','unet-results.js','favicon.svg','.nojekyll'].forEach(requireFile);
for(const file of ['app.js','content.js','site-data.js','unet-results.js'])new vm.Script(fs.readFileSync(path.join(root,file),'utf8'),{filename:file});
const context={window:{}};vm.runInNewContext(fs.readFileSync(path.join(root,'content.js'),'utf8'),context);vm.runInNewContext(fs.readFileSync(path.join(root,'site-data.js'),'utf8'),context);
const C=context.window.HARBOR_CONTENT,D=context.window.HARBOR_DATA;
if(C.chapters.length!==8||D.points.length!==4)throw Error('Expected eight chapters and four existing correspondences');
for(const p of D.points){if(!p.sourcePixel?.length||!p.target?.length)throw Error(`Missing coordinates: ${p.id}`);for(const a of [p.historical,p.modern]){requireFile(a.src);if(a.x<0||a.x>100||a.y<0||a.y>100)throw Error(`Invalid display marker: ${p.id}`);}}
for(const a of Object.values(C.assets))requireFile(a.src);
for(const m of C.modelMetrics){if(m.status==='pending'&&m.value!=='xxxxx')throw Error('Pending U-Net metrics must remain xxxxx');if(m.status==='available'&&(!Number.isFinite(Number(m.value))||Number(m.value)<0||Number(m.value)>1))throw Error('Available IoU must be a real value from zero to one');}
for(const key of ['nova','registered','labels','prediction','colab','fortPosition','boundaries','measurements','uncertainty']){if(!['pending','available'].includes(C.results[key].status))throw Error(`Invalid result status ${key}`);}
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');if(/(?:src|href)="\//.test(html))throw Error('Root-relative assets break GitHub Pages project URLs');
console.log('PASS: JS syntax, eight chapters, four original point records, all current assets, marker bounds, pending model metrics, and relative GitHub Pages entry paths.');

requireFile('assets/modern-harbor-overview.json');
if(Object.keys(C.unetResults).length!==3||C.sourceGroups.length<7)throw Error('Missing U-Net result interfaces or final source groups');
if(D.folds.length!==4||D.fortPredictions.length!==5)throw Error('Expected all four folds and all-five fort predictions');
console.log('PASS: final source groups, modern overview provenance, U-Net result interfaces and full existing fold/prediction rows.');
