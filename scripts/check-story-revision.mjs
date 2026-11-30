// Browser QA with the already-installed Edge and built-in CDP; no downloads.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=path.join(root,'.cache/site-qa');fs.mkdirSync(out,{recursive:true});
const edge='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const browser=spawn(edge,['--headless=new','--disable-gpu','--in-process-gpu','--no-sandbox','--disable-gpu-sandbox','--disable-background-networking','--no-first-run','--no-default-browser-check','--disable-extensions','--remote-allow-origins=*','--remote-debugging-port=9347',`--user-data-dir=${path.join(out,'browser-profile-'+process.pid)}`,'about:blank'],{windowsHide:true,stdio:['ignore','ignore','pipe']});
browser.stderr.on('data',data=>fs.appendFileSync(path.join(out,'edge.log'),data));
let ws;
const keepAlive=setInterval(()=>{},1000);
const delay=ms=>new Promise(r=>setTimeout(r,ms));
const errors=[];const results=[];
try{
  let targets;for(let i=0;i<60;i++){try{targets=await(await fetch('http://127.0.0.1:9347/json/list')).json();if(targets.some(t=>t.type==='page'))break;}catch{}await delay(200);}
  if(!targets)throw Error('Local Edge debugging endpoint unavailable');
  const target=targets.find(t=>t.type==='page');ws=new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
  let counter=0;const pending=new Map();
  ws.addEventListener('message',event=>{const m=JSON.parse(event.data);if(m.id&&pending.has(m.id)){const {resolve,reject}=pending.get(m.id);pending.delete(m.id);if(m.error)reject(Error(m.error.message));else resolve(m.result);}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text+' '+JSON.stringify(m.params.exceptionDetails.exception));});
  ws.addEventListener('close',event=>console.log(`CDP closed: ${event.code} ${event.reason}`));
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++counter;const timeout=setTimeout(()=>{pending.delete(id);reject(Error(`CDP timeout: ${method}; readyState ${ws.readyState}`));},25000);pending.set(id,{resolve:v=>{clearTimeout(timeout);resolve(v);},reject:e=>{clearTimeout(timeout);reject(e);}});ws.send(JSON.stringify({id,method,params}));});
  const evaluate=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
  const assert=(condition,name)=>{if(!condition)throw Error(name);results.push(name);};
  const settle=async()=>{await delay(450);await evaluate(`new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))`);};
  const shot=async name=>{const r=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync(path.join(out,name),Buffer.from(r.data,'base64'));};



  await send('Page.enable');await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:'http://127.0.0.1:5173/'});await delay(1000);
  assert(await evaluate(`document.querySelectorAll('.chapter').length===8`),'eight chapters retained');
  assert(await evaluate(`window.HARBOR_DATA.points.map(p=>p.id).join('|')==='C01-A|C02-R|C03-R|K02-A'`),'original point record identifiers unchanged');
  assert(await evaluate(`[...document.querySelectorAll('[data-point]')].every((b,i)=>b.textContent.trim().startsWith('P'+(i+1)))`),'point controls display P1 through P4 with place names');
  await evaluate(`document.querySelector('#worlds').scrollIntoView({block:'center'})`);await settle();
  assert(await evaluate(`document.querySelector('.harbor-history').getAttribute('href').includes('unwarped')&&!document.querySelector('.harbor-history').hasAttribute('transform')`),'chapter 02 uses unwarped historical crop');
  await shot('plain-unwarped-comparison.png');
  await evaluate(`document.querySelector('[data-method-step="formula"]').scrollIntoView({block:'center'})`);await settle();
  assert(await evaluate(`document.querySelector('#method-frame').dataset.mode==='formula'&&!document.querySelector('#formula-view').hidden`),'formula scroll step precedes the animation');
  await evaluate(`document.querySelector('[data-equation-point="1"]').click()`);
  assert(await evaluate(`document.querySelector('#formula-source').textContent.startsWith('P2')&&document.querySelector('#formula-x').textContent.includes('X')&&document.querySelector('[data-equation-point="1"]').getAttribute('aria-pressed')==='true'`),'one pair selection highlights both equations');
  await shot('plain-formula.png');
  await evaluate(`document.querySelector('[data-method-step="demo"]').scrollIntoView({block:'center'})`);await settle();
  assert(await evaluate(`document.querySelector('#method-frame').dataset.mode==='demo'&&document.querySelectorAll('#demo-sheet > path').length===0`),'larger animation has no decorative polyline');
  await evaluate(`document.querySelector('[data-demo-step="5"]').click()`);await settle();await shot('plain-demo.png');
  assert(await evaluate(`document.querySelectorAll('#demo-final-errors line').length===4`),'existing final-fit illustration retains residuals');
  await evaluate(`document.querySelector('[data-align-step="errors"]').scrollIntoView({block:'center'})`);await settle();
  await evaluate(`document.querySelectorAll('#alignment-frame [data-tip]')[1].dispatchEvent(new MouseEvent('pointerenter',{clientX:400,clientY:400}))`);
  assert(await evaluate(`(()=>{const t=document.querySelector('.chart-tooltip').textContent;return t.includes('Held-out point: P2')&&t.includes('1,141 m')&&!t.includes('bearing')&&!t.includes('training')})()`),'error tooltip uses concise P2 label and real error');
  await shot('plain-error-tooltip.png');
  await evaluate(`document.querySelector('[data-align-step="sensitivity"]').scrollIntoView({block:'center'})`);await settle();
  assert(await evaluate(`document.querySelectorAll('#alignment-frame [data-tip]').length===5&&document.querySelector('.scatter').getAttribute('viewBox')==='0 0 900 600'`),'expanded plot retains four folds and separate final estimate');
  await shot('plain-fort-predictions.png');
  await evaluate(`document.querySelector('[data-align-step="registered"]').scrollIntoView({block:'center'})`);await settle();
  assert(await evaluate(`document.querySelector('#final-historical').getAttribute('href')==='assets/harbor-common-historical.png'`),'later result reuses existing affine asset');
  await evaluate(`const input=document.querySelector('#final-opacity');input.value=30;input.dispatchEvent(new Event('input'))`);
  assert(await evaluate(`document.querySelector('#final-historical').getAttribute('opacity')==='0.3'`),'affine result opacity control works');await shot('plain-affine-result.png');
  assert(await evaluate(`document.documentElement.scrollWidth<=innerWidth`),'desktop has no horizontal overflow');
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(300);
  await evaluate(`document.querySelector('#method').scrollIntoView({block:'start'})`);await settle();
  assert(await evaluate(`document.documentElement.scrollWidth<=innerWidth`),'mobile has no horizontal overflow');await shot('plain-mobile-method.png');
  assert(errors.length===0,'no uncaught browser exceptions');
  fs.writeFileSync(path.join(out,'plain-results.json'),JSON.stringify({passed:results,errors},null,2));console.log(JSON.stringify({passed:results,errors},null,2));
  ws.send(JSON.stringify({id:++counter,method:'Browser.close'}));await delay(250);
}finally{clearInterval(keepAlive);ws?.close();browser.kill();}
