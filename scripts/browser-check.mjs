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
  await send('Page.navigate',{url:'http://127.0.0.1:5173/'});await delay(1100);
  assert(await evaluate(`document.querySelectorAll('#visual-stage .stage-pane').length===8`),'one persistent stage owns eight visual panes');
  assert(await evaluate(`!document.querySelector('#play-comparison')`),'automatic map loop and pause control removed');
  assert(await evaluate(`document.documentElement.scrollWidth<=innerWidth`),'desktop has no horizontal overflow');
  await shot('stage-opening.png');
  const chapterTargets=['fort','worlds','ground','method','align','model','change','sources'];
  const frames=[];
  for(const id of chapterTargets){await evaluate(`document.querySelector('#${id}').scrollIntoView({block:'start'})`);await settle();frames.push(await evaluate(`(()=>{const r=document.querySelector('#visual-stage').getBoundingClientRect(),p=document.querySelector('#visual-stage .stage-pane:not([hidden]) .pane-media').getBoundingClientRect();return {id:'${id}',top:r.top,x:p.x,y:p.y,width:p.width,height:p.height}})()`));}
  assert(Math.max(...frames.map(x=>x.y))-Math.min(...frames.map(x=>x.y))<1,'frame top is fixed across chapter changes');
  assert(Math.max(...frames.map(x=>x.height))-Math.min(...frames.map(x=>x.height))<1,'frame height is fixed across chapter changes');
  await evaluate(`document.querySelector('#worlds').scrollIntoView({block:'start'})`);await settle();
  const reveal=await evaluate(`(async()=>{const e=document.querySelector('#worlds'),base=e.getBoundingClientRect().top+scrollY,h=e.offsetHeight,arr=[];for(const p of [.05,.5,.95,.5,.05]){scrollTo(0,base+h*p-innerHeight*.5);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));const mask=document.querySelector('#harbor-reveal-mask'),image=document.querySelector('.harbor-modern image');arr.push({progress:+document.querySelector('.rough-frame').dataset.reveal,maskHeight:+mask.getAttribute('height'),transform:image.getAttribute('transform'),x:image.getAttribute('x'),y:image.getAttribute('y')});}return arr;})()`);
  assert(reveal[0].maskHeight<reveal[1].maskHeight&&reveal[1].maskHeight<reveal[2].maskHeight&&reveal[3].maskHeight>reveal[4].maskHeight,'scroll reveals from below and reverses on upward scroll');
  assert(reveal.every(x=>x.transform===null&&x.x==='0'&&x.y==='0'),'modern image stays at fixed source coordinates');
  await evaluate(`const w=document.querySelector('#worlds');scrollTo(0,w.offsetTop+w.offsetHeight*.5-innerHeight*.5)`);await settle();await shot('stage-map-half.png');
  await evaluate(`const scene=document.querySelector('#worlds');scrollTo(0,scene.getBoundingClientRect().top+scrollY+scene.offsetHeight*.5-innerHeight*.5)`);await settle();await shot('stage-map-reveal.png');
  for(const id of ['C01-A','C02-R','C03-R','K02-A']){await evaluate(`document.querySelector('[data-gcp-step="${id}"]').scrollIntoView({block:'center'})`);await settle();assert(await evaluate(`document.querySelector('[data-point="${id}"]').getAttribute('aria-selected')==='true'`),id+' follows its narrative paragraph');}
  await evaluate(`document.querySelector('[data-point="C01-A"]').click()`);assert(await evaluate(`document.querySelector('[data-point="C01-A"]').getAttribute('aria-selected')==='true'`),'point buttons retain manual control');await shot('stage-gcp.png');
  await evaluate(`document.querySelector('#method').scrollIntoView({block:'center'});document.querySelector('[data-demo-step="5"]').click()`);await settle();await shot('stage-method.png');
  await evaluate(`document.querySelector('[data-align-step="sensitivity"]').scrollIntoView({block:'center'})`);await settle();assert(await evaluate(`document.querySelectorAll('#alignment-frame [data-tip]').length===5`),'diagnostics remain interactive inside stage');await shot('stage-diagnostics.png');
  const continuous=await evaluate(`(async()=>{const end=document.querySelector('#change').offsetTop,ys=[];for(const direction of [1,-1]){for(let y=direction===1?0:end;direction===1?y<=end:y>=0;y+=direction*250){scrollTo(0,y);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));ys.push(document.querySelector('#visual-stage').getBoundingClientRect().top);if(Math.abs(scrollY-y)>2)throw Error('scroll jump');}}return Math.max(...ys)-Math.min(...ys)})()`);
  assert(continuous<1,'continuous down/up scroll keeps the global stage stationary');
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(450);
  assert(await evaluate(`document.querySelectorAll('#visual-stage .stage-pane').length===0&&document.querySelectorAll('#story-flow .scene .stage-pane').length===8`),'mobile reparents visuals into natural document order');
  assert(await evaluate(`getComputedStyle(document.querySelector('#worlds .scene')).position==='static'`),'mobile scenes are not sticky');
  assert(await evaluate(`document.documentElement.scrollWidth<=innerWidth`),'mobile has no horizontal overflow');
  await evaluate(`document.querySelector('#worlds').scrollIntoView({block:'start'})`);await settle();await shot('stage-mobile-map.png');
  await evaluate(`document.querySelector('#ground').scrollIntoView({block:'start'})`);await settle();await shot('stage-mobile-gcp.png');
  await send('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});await delay(300);
  assert(await evaluate(`document.querySelectorAll('#visual-stage .stage-pane').length===8`),'resizing back preserves the single stage');
  assert(errors.length===0,'no uncaught browser errors');
  fs.writeFileSync(path.join(out,'stage-results.json'),JSON.stringify({passed:results,frames,reveal,errors},null,2));console.log(JSON.stringify({passed:results,errors},null,2));
  ws.send(JSON.stringify({id:++counter,method:'Browser.close'}));await delay(250);
}finally{clearInterval(keepAlive);ws?.close();browser.kill();}

