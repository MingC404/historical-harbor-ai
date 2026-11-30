import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=path.join(root,'docs');
fs.mkdirSync(path.join(out,'assets'),{recursive:true});
// Small CSV parser: handles quoted commas, escaped quotes, BOM and CRLF.
function csv(text){const rows=[];let row=[],cell='',quoted=false;for(let i=0;i<text.length;i++){const c=text[i];if(c==='"'){if(quoted&&text[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}else if(c===','&&!quoted){row.push(cell);cell='';}else if(c==='\n'&&!quoted){row.push(cell.replace(/\r$/,''));if(row.some(Boolean))rows.push(row);row=[];cell='';}else cell+=c;}if(cell||row.length){row.push(cell.replace(/\r$/,''));rows.push(row);}const keys=rows.shift().map(s=>s.replace(/^\uFEFF/,''));return rows.map(r=>Object.fromEntries(keys.map((k,i)=>[k,r[i]??''])));}
const read=p=>fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,'');
const points=csv(read('data/narrows_trial_points.csv'));
const manifest=JSON.parse(read('data/reference/review_imagery_manifest.json'));
const diagnostic=JSON.parse(read('data/diagnostics/affine_loocv/run_metadata.json'));
const folds=csv(read('data/diagnostics/affine_loocv/loocv.csv'));
const fortPredictions=csv(read('data/diagnostics/affine_loocv/fort_lafayette_predictions.csv'));
const assets={
  'fort-lafayette.jpg':'data/previews/loc_2004629241_fort_lafayette_context.jpg',
  'historical-chart.jpg':'data/previews/loc_2004629241_overview.jpg',
  'narrows.jpg':'data/previews/loc_2004629241_narrows_detail.jpg',
  'affine-diagnostics.png':'data/diagnostics/affine_loocv/diagnostics.png',
  'trial-points.csv':'data/narrows_trial_points.csv',
  'loocv.csv':'data/diagnostics/affine_loocv/loocv.csv',
  'fort-predictions.csv':'data/diagnostics/affine_loocv/fort_lafayette_predictions.csv',
  'triangle-geometry.csv':'data/diagnostics/affine_loocv/triangle_geometry.csv'
};
const data=points.map(p=>{const m=manifest.find(m=>m.id===p.parent_candidate);if(!m)throw Error(`No asset context for ${p.id}`);const prefix=p.parent_candidate;assets[`${prefix}-historical.jpg`]=`data/previews/georef_review/${prefix}_historical.jpg`;assets[`${prefix}-modern.jpg`]=`data/previews/georef_review/${prefix}_modern.jpg`;return {id:p.id,sourcePixel:[+p.source_pixel_x,+p.source_pixel_y],target:[p.target_x_3857,p.target_y_3857],uncertainty:p.position_uncertainty_ground_m,historical:{src:`assets/${prefix}-historical.jpg`,x:(+p.source_pixel_x-m.historical_x+.5)/m.historical_width*100,y:(+p.source_pixel_y-m.historical_y+.5)/m.historical_height*100},modern:{src:`assets/${prefix}-modern.jpg`,x:(+p.modern_mosaic_pixel_x+.5)/768*100,y:(+p.modern_mosaic_pixel_y+.5)/768*100}};});
const missing=[];for(const [name,source] of Object.entries(assets)){const from=path.join(root,source);if(fs.existsSync(from))fs.copyFileSync(from,path.join(out,'assets',name));else missing.push({name,source});}
const summary={loocvRmse:diagnostic.loocv_rmse_ground_m,maxError:diagnostic.loocv_max_ground_m,fortSpread:diagnostic.fort_max_pairwise_ground_m,trainingRmse:diagnostic.all4_training_rmse_ground_m};
fs.writeFileSync(path.join(out,'site-data.js'),`/* Existing output rows, copied for display. No fitting or research recomputation. */\nwindow.HARBOR_DATA = ${JSON.stringify({points:data,diagnostics:summary,folds,fortPredictions,missingAssets:missing},null,2)};\n`);
fs.writeFileSync(path.join(out,'asset-provenance.json'),JSON.stringify({generatedFor:'presentation website',sourceFilesUnchanged:true,assets,presentationAssets:['assets/modern-harbor-overview.jpg','assets/modern-harbor-overview.json','assets/harbor-common-historical.png','assets/harbor-common-modern.jpg','assets/harbor-common-frame.json','assets/historical-unwarped-context.jpg','assets/historical-unwarped-display.json']},null,2));
console.log(`Static site prepared: docs/ (${Object.keys(assets).length} local assets, ${missing.length} missing). No research computation performed.`);
if(missing.length)console.warn('Missing assets will display placeholders:',missing);
