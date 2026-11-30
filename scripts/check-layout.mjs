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
  await send('Page.navigate',{url:'http://127.0.0.1:5173/'});await delay(900);
  assert(await evaluate(`(()=>{const a=document.querySelector('#visual-stage').getBoundingClientRect(),b=document.querySelector('#story-flow').getBoundingClientRect();return Math.abs(a.width/b.width-2)<.02&&Math.abs(a.height-innerHeight)<1})()`),'wide desktop ratio is 2:1 with a viewport-height stage');
  assert(await evaluate(`document.querySelector('#stage-page').textContent==='01 / 08'&&document.querySelectorAll('.narrative-page').length===8`),'chapter page numbers derive from eight actual sections');
  assert(await evaluate(`document.querySelector('h1').nextElementSibling.textContent==='MUSA 6950 AI for Urban Sustainability final project'&&document.querySelector('#colophon').textContent.trim()===''`),'course information appears below the title and the footer label is removed');
  await shot('layout-wide-opening.png');
  await evaluate(`document.querySelector('[data-align-step="sensitivity"]').scrollIntoView({block:'center'})`);await settle();
  assert(await evaluate(`document.querySelector('#stage-page').textContent==='05 / 08'`),'stage page number tracks active chapter');
  const sizes=await evaluate(`(()=>{const svg=document.querySelector('svg.chart'),s=svg.getScreenCTM().a;return {font:parseFloat(getComputedStyle(svg.querySelector('text')).fontSize)*s,r:+svg.querySelector('circle').getAttribute('r')*s}})()`);
  assert(Math.abs(sizes.font-10)<2&&Math.abs(sizes.r-6)<.1,'statistical labels and dots retain compact screen sizes');
  await shot('layout-wide-diagnostics.png');
  await send('Emulation.setDeviceMetricsOverride',{width:1100,height:900,deviceScaleFactor:1,mobile:false});await delay(300);
  assert(await evaluate(`Math.abs(document.querySelector('#visual-stage').getBoundingClientRect().width/document.querySelector('#story-flow').getBoundingClientRect().width-1.5)<.02`),'narrow desktop ratio is 3:2');
  assert(await evaluate(`document.documentElement.scrollWidth<=innerWidth`),'narrow desktop does not overflow');
  await shot('layout-narrow-desktop.png');
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(300);
  await evaluate(`scrollTo(0,0)`);await settle();
  assert(await evaluate(`document.querySelectorAll('#story-flow .scene .stage-pane').length===8&&document.documentElement.scrollWidth<=innerWidth`),'mobile remains stacked without overflow');
  await shot('layout-mobile-opening.png');
  assert(errors.length===0,'no browser exceptions');
  fs.writeFileSync(path.join(out,'layout-results.json'),JSON.stringify({passed:results,errors},null,2));console.log(JSON.stringify({passed:results,errors},null,2));
  ws.send(JSON.stringify({id:++counter,method:'Browser.close'}));await delay(250);
}finally{clearInterval(keepAlive);ws?.close();browser.kill();}
