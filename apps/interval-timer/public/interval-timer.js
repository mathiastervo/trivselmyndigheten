// <interval-timer>: runs on its own page (index.html) and inside the Trivselmyndigheten shell.
// The page around it must load the Barlow fonts, since @font-face does not work in Shadow DOM.
import { times, due, upcoming } from './schedule.js';

const TEMPLATE = `
<style>
:host{display:block;color-scheme:light dark;--bg:light-dark(#fff,#14160e);--ink:light-dark(#1a1d10,#f1f3e6);--soft:light-dark(#eff1e3,#24281a);--line:light-dark(#7d8268,#7f8569);--work:#4f5e1c;--rest:#0b5a86;--mut:light-dark(#575c45,#b9bea5)}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
:host{background:var(--bg);color:var(--ink);font:16px/1.5 Barlow,system-ui,sans-serif;overflow-x:clip}
h1,h2,.num{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-weight:700;line-height:1.05;margin:0;font-variant-numeric:tabular-nums}
button,input{font:inherit;color:inherit}
button{min-height:44px;min-width:44px;border:0;border-radius:8px;cursor:pointer;background:var(--soft);font-weight:600;padding:0 14px;touch-action:manipulation}
button:disabled{opacity:.35;cursor:default}
:focus-visible{outline:3px solid currentColor;outline-offset:2px}
.in{max-width:900px;margin:auto;padding-inline:max(16px,4vw)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>
<style>
#top{background:var(--work);color:#fff;padding-block:28px 32px}
#top h1{font-size:32px}
#total{font-size:clamp(104px,26vw,190px);line-height:.95;margin-block:10px 4px}
#programs{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
#programs button{background:#0004;color:#fff;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#programs button[aria-pressed=true]{background:#fff;color:#1d1512}
.strip{display:flex;gap:4px;height:34px}
.strip i{display:block;border-radius:3px}
.go{background:#fff;color:#1d1512;font-size:22px;min-height:60px;width:100%;margin-top:22px}
</style>
<div id="edit">
<header id="top"><div class="in">
<h1>Intervalltimer</h1>
<div id="programs" role="group" aria-label="Program"></div>
<div id="total" class="num"></div>
<p id="sum" style="margin:0 0 16px"></p>
<div class="strip" id="strip" aria-hidden="true"></div>
<button class="go" id="start">Starta</button>
</div></header>
<style>
#list{padding:0;margin:0;list-style:none}
#list li{padding-block:24px;border-bottom:1px solid var(--line)}
.head{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.head input{flex:1 1 170px;font:700 28px/1.4 "Barlow Condensed","Arial Narrow",sans-serif;background:none;border:0;border-bottom:2px solid transparent;padding:2px 0;min-height:44px}
.head input:hover,.head input:focus{border-color:var(--line)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(148px,1fr));gap:16px;margin-top:14px}
.f label{display:block;font-size:15px;color:var(--mut);margin-bottom:4px}
.st{display:flex;background:var(--soft);border-radius:8px}
.st input{flex:1;width:100%;text-align:center;border:0;background:none;font:700 30px/1 "Barlow Condensed","Arial Narrow",sans-serif;min-height:54px;padding:0}
.st input::placeholder{color:var(--mut);opacity:1}
.st button{font-size:24px;padding:0;background:none;min-height:54px}
@media(max-width:480px){.head input{flex-basis:100%}}
#list .f:only-child{max-width:420px}
.row{display:flex;gap:10px;flex-wrap:wrap;padding-block:22px}
#program{padding-block:24px;border-bottom:1px solid var(--line)}
#program label{display:block;font-size:15px;color:var(--mut)}
#remind{margin-top:40px;padding-block:28px 40px;border-top:1px solid var(--line)}
#remind h2{font-size:28px}
#remind p{margin:8px 0 0;max-width:62ch}
#remind .mut{color:var(--mut);font-size:15px}
#times{font-weight:600}
#testsound{margin-top:14px}
.time{width:100%;min-height:54px;border:0;border-radius:8px;background:var(--soft);text-align:center;font:700 26px/1 "Barlow Condensed","Arial Narrow",sans-serif}
#toast{position:fixed;inset:auto 16px 16px;margin:auto;max-width:360px;background:var(--ink);color:var(--bg);border-radius:8px;padding:8px 8px 8px 16px;display:flex;justify-content:space-between;align-items:center}
#toast button{background:var(--bg);color:var(--ink)}
</style>
<div class="in">
<div id="program"></div>
<ol id="list"></ol>
<div class="row"><button id="add">Lägg till intervallblock</button><button id="addrest">Lägg till viloblock</button></div>
<div class="grid" id="opts"></div>
<section id="remind" aria-labelledby="remind-h">
<h2 id="remind-h">Påminnelser</h2>
<p>Fördela programmet jämnt över dagen och få en notis när det är dags.</p>
<div class="grid" id="when"></div>
<p id="times" role="status"></p>
<p id="next-time"></p>
<button id="testsound">Testa ljudet</button>
<p class="mut">Fungerar så länge timern är öppen i en flik. Du får en testnotis när du slår på påminnelser. Syns den inte, tillåt webbläsaren under notiser i datorns inställningar.</p>
</section>
</div>
<div id="toast" role="status" hidden><span id="msg"></span><button id="undo">Ångra</button></div>
</div>
<style>
#run{position:fixed;inset:0;display:flex;flex-direction:column;justify-content:space-between;background:var(--work);color:#fff;padding:20px max(16px,4vw);text-align:center;overflow:auto}
#run[data-k=rest]{background:var(--rest)}
#run[data-k=ready]{background:#ffd03b;color:#1d1512}
#run[data-k=done]{background:#1d1512}
#phase{font-size:clamp(40px,10vmin,84px)}
#big{font-size:min(46vw,46vh);line-height:.9}
#rep{font-size:clamp(30px,8vmin,60px)}
#run p{margin:4px 0;font-size:18px}
#bar{position:relative;margin-bottom:8px}
#mark{position:absolute;top:-6px;bottom:-6px;width:4px;margin-left:-2px;background:currentColor;border-radius:2px;outline:2px solid #0005}
.ctl{display:grid;grid-template-columns:1fr 1fr 2fr 1fr;gap:8px;max-width:640px;width:100%;margin:12px auto 0}
.ctl button{background:#fff;color:#1d1512;min-height:60px;padding:0 4px}
</style>
<section id="run" data-k="ready" aria-label="Pågående pass" hidden>
<div><div id="phase" class="num"></div><p id="where"></p></div>
<div><div id="big" class="num" role="timer"></div><div id="rep" class="num"></div></div>
<div><p id="next"></p>
<div id="bar"><div class="strip" id="strip2" aria-hidden="true"></div><div id="mark"></div></div>
<p id="left"></p>
<div class="ctl"><button id="stop">Stoppa</button><button id="back">Förra</button><button id="pause">Pausa</button><button id="skip">Nästa</button></div></div>
</section>
`;

// Starts the timer in a shadow root and returns a function that stops it
function mount(root) {
root.innerHTML=TEMPLATE;
const $=i=>root.getElementById(i), KEY='interval-timer-v2', OLD='interval-timer-v1';
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const LIM={reps:[1,500],work:[.5,3600],rest:[0,3600],rounds:[1,50],ready:[0,120],n:[1,24]};
const WHOLE=['reps','rounds','n'];
const FIELDS=[['reps','Repetitioner'],['work','Arbete, sekunder'],['rest','Vila, sekunder']];
const OPTS=[['rounds','Antal varv'],['ready','Nedräkning före start']];
// D is everything that is saved, and S is the open program. Changes are saved as they are made.
const program=(o={})=>({id:Date.now().toString(36)+Math.random().toString(36).slice(2,8),name:'',mods:[],rounds:1,ready:5,...o,remind:{on:false,n:3,from:'08:00',to:'20:00',...o.remind}});
let D={programs:[program()],open:0,sound:true},S=D.programs[0];
const pick=i=>{D.open=Math.min(Math.max(0,i),D.programs.length-1);S=D.programs[D.open]};
// New blocks and programs get a real name with the next free number, which then stays the same
const next=(word,list)=>word+' '+(1+Math.max(0,...list.map(x=>+(x.name.match(`^${word} (\\d+)$`)?.[1]??0))));
// Older saves can hold blocks and programs without a name
function nameAll(){
  for(const p of D.programs){p.name||=next('Program',D.programs);for(const m of p.mods)m.name||=isRest(m)?'Vila':next('Block',p.mods)}
}
const good=s=>s&&Array.isArray(s.mods)&&s.mods.length;
const clean=(k,v)=>{v=parseFloat(String(v).replace(/\s/g,'').replace(',','.'));if(!isFinite(v))return null;
  v=WHOLE.includes(k)?Math.round(v):Math.round(v*10)/10;return Math.min(LIM[k][1],Math.max(LIM[k][0],v))};
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(D))}catch{}};
const fmt=s=>{s=Math.max(0,Math.ceil(s-1e-6));const h=Math.floor(s/3600),m=Math.floor(s/60)%60,p=n=>String(n).padStart(2,'0');return (h?h+':'+p(m):m)+':'+p(s%60)};
const isRest=m=>m.type==='rest';
const num=i=>S.mods.slice(0,i+1).filter(m=>!isRest(m)).length; // rest modules are not numbered
// Swedish number format: 7,5 and 3600 and 25 000. Units follow after a space that never breaks the line
const swedish=new Intl.NumberFormat('sv-SE',{maximumFractionDigits:1,useGrouping:'min2'});
const sv=n=>swedish.format(n),sec=n=>sv(n)+'\u00a0s';
// Earlier saves kept the rest between modules as a "gap" on each module: turn it into rest modules
const migrate=s=>({...s,mods:s.mods.flatMap((m,i)=>{const {gap,...o}=m;
  return gap>0&&(i<s.mods.length-1||s.rounds>1)?[o,{type:'rest',name:'',rest:gap}]:[o]})});
// Modules in playing order
function plan(){
  const l=[];for(let c=1;c<=S.rounds;c++)S.mods.forEach((m,i)=>l.push([m,i,c]));
  return l;
}

// Flatten the workout into timed segments
function build(){
  const segs=[];let t=0;
  const add=(k,d,x)=>{if(d>0){segs.push({k,d,t,...x});t+=d}};
  add('ready',S.ready,{m:0,r:1,round:1});
  for(const [m,i,c] of plan()){
    if(isRest(m)){add('rest',m.rest,{m:i,round:c});continue}
    for(let r=1;r<=m.reps;r++){add('work',m.work,{m:i,r,round:c});if(r<m.reps)add('rest',m.rest,{m:i,r,round:c})}
  }
  return {segs,total:t};
}
function strip(){
  return plan().map(([m])=>{
    if(isRest(m))return `<i style="flex:${m.rest} 1 0;background:#fff5"></i>`;
    const cyc=m.work+m.rest,on=m.work/cyc*100,d=m.reps*cyc-m.rest;
    return `<i style="flex:${d} 1 0;background:linear-gradient(90deg,#fff ${on}%,#fff5 ${on}%) 0 0/${m.reps>1?cyc/d*100:100}% 100% repeat-x"></i>`}).join('');
}
function summary(){
  const w=build();
  $('total').textContent=fmt(w.total-S.ready);
  const n=S.mods.reduce((a,m)=>a+(m.reps||0),0)*S.rounds;
  $('sum').textContent=!S.mods.length?'Lägg till ett intervallblock för att komma igång.':S.mods.map(m=>isRest(m)?`${sec(m.rest)} vila`:`${m.reps}\u00a0×\u00a0${sec(m.work)} arbete, ${sec(m.rest)} vila`).join(', sedan ')+(S.rounds>1?`. Allt körs ${S.rounds} gånger`:'')+`. Totalt ${sv(n)} ${n===1?'repetition':'repetitioner'}.`;
  $('strip').innerHTML=strip();
  $('start').disabled=w.total<=S.ready;
  $('programs').innerHTML=D.programs.map((p,i)=>`<button data-p="${i}" aria-pressed="${i===D.open}">${esc(p.name)}</button>`).join('')+'<button id="new">+ Nytt program</button>';
  const list=times(S.remind);
  showNext();
  $('times').textContent=!list?'Tiderna ryms inte. Välj färre gånger eller en senare sista tid.':(list.length>1?'Varje dag: ':'Varje dag kl. ')+list.join(', ');
  save();
}
const field=(i,k,l,v)=>`<div class="f"><label for="${k}-${i}">${l}</label><div class="st"><button data-s="-1" data-i="${i}" data-k="${k}" aria-label="Minska: ${l}">−</button><input id="${k}-${i}" data-i="${i}" data-k="${k}" inputmode="decimal" autocomplete="off" value="${esc(sv(v))}"><button data-s="1" data-i="${i}" data-k="${k}" aria-label="Öka: ${l}">+</button></div></div>`;
function showNext(){const list=times(S.remind);$('next-time').textContent=list&&reminding(S)?`Nästa påminnelse: ${upcoming(list,Date.now())}`:''}
const timeField=(k,l)=>`<div class="f"><label for="${k}">${l}</label><input class="time" type="time" id="${k}" data-i="remind" data-k="${k}" value="${esc(S.remind[k])}"></div>`;
function render(){
  $('program').innerHTML=`<label for="name-all">Programmets namn</label><div class="head"><input id="name-all" data-i="all" data-k="name" maxlength="40" value="${esc(S.name)}"><button id="copyprogram">Kopiera program</button><button id="delprogram"${D.programs.length>1?'':' disabled'}>Ta bort program</button></div>`;
  $('when').innerHTML=field('remind','n','Gånger per dag',S.remind.n)+timeField('from','Första tiden')+timeField('to','Sista tiden')+`<div class="f"><label for="remindme">Påminn mig</label><button id="remindme" aria-pressed="${reminding(S)}" style="width:100%;min-height:54px">${reminding(S)?'På':'Av'}</button></div>`;
  $('list').innerHTML=S.mods.map((m,i)=>`<li><div class="head"><input id="name-${i}" data-i="${i}" data-k="name" maxlength="40" aria-label="Blockets namn" value="${esc(m.name)}">
<button data-a="up" data-i="${i}" aria-label="Flytta upp"${i?'':' disabled'}>↑</button><button data-a="down" data-i="${i}" aria-label="Flytta ned"${i<S.mods.length-1?'':' disabled'}>↓</button><button data-a="copy" data-i="${i}">Kopiera</button><button data-a="del" data-i="${i}"${S.mods.length>1?'':' disabled'}>Ta bort</button></div>
<div class="grid">${(isRest(m)?[['rest','Sekunder']]:FIELDS).map(([k,l])=>field(i,k,l,m[k])).join('')}</div></li>`).join('');
  $('opts').innerHTML=OPTS.map(([k,l])=>field('all',k,l,S[k])).join('')+`<div class="f"><label for="sound">Ljudsignaler</label><button id="sound" aria-pressed="${D.sound}" style="width:100%;min-height:54px">${D.sound?'På':'Av'}</button></div>`;
  summary();
}
const obj=i=>i==='all'?S:i==='remind'?S.remind:S.mods[+i], isTime=k=>k==='from'||k==='to';
$('edit').addEventListener('input',e=>{const {i,k}=e.target.dataset;if(!k)return;
  if(k==='name'){const v=e.target.value.trim();if(!v)return;obj(i).name=v}else if(isTime(k)){if(!e.target.value)return;obj(i)[k]=e.target.value}else{const v=clean(k,e.target.value);if(v===null)return;obj(i)[k]=v}summary()});
const shown=(i,k)=>k==='name'||isTime(k)?obj(i)[k]:sv(obj(i)[k]);
// Entering a number field empties it, with the old value as a hint. Entering a name selects it, so that
// it can be replaced, cleared or edited.
$('edit').addEventListener('focusin',e=>{const f=e.target,{i,k}=f.dataset;if(f.tagName!=='INPUT'||isTime(k))return;
  if(k==='name')requestAnimationFrame(()=>{if(root.activeElement===f)f.select()});
  else{f.placeholder=shown(i,k);f.value=''}});
// Leaving a field shows what is saved, so an empty field gets its old value back
$('edit').addEventListener('focusout',e=>{const {i,k}=e.target.dataset;if(e.target.tagName==='INPUT'&&obj(i))e.target.value=shown(i,k)});
let gone=null,toastT,frameId;
function notice(msg,action=null,label='Ångra',stay=false){gone=action;$('undo').hidden=!action;$('undo').textContent=label;$('msg').textContent=msg;$('toast').hidden=false;clearTimeout(toastT);if(!stay)toastT=setTimeout(()=>$('toast').hidden=true,7000)}
// Reminders: a notification, a message on the page and a sound when it is time, while the page is open.
// The message is there because the computer can hide notifications without telling the page.
const allowed=()=>window.Notification?.permission==='granted', reminding=p=>p.remind.on&&allowed();
let latest=null;
function ping(){hush();for(const n of[0,.35,.7])beep(ac.currentTime+n+.05,1046,.2)}
function notify(title,body,tag,click){
  try{
    latest?.close();
    // A notification with the same tag as an earlier one replaces it silently, so each one needs its own
    latest=new Notification(title,{body,tag,requireInteraction:true});
    latest.onclick=e=>{window.focus();e.target?.close();if(!signal.aborted)click?.()};
  }catch{} // Android only allows notifications from a service worker
}
async function toggleRemind(){
  const p=S,want=!reminding(p);
  if(D.sound)audio(); // sound needs a click first
  if(want&&window.Notification&&!allowed())await Notification.requestPermission();
  if(signal.aborted)return;
  p.remind.on=want&&allowed();
  render();$('remindme').focus();
  if(!want)return;
  if(!allowed())return notice('Tillåt notiser för sidan i webbläsaren först');
  const list=times(p.remind);
  notify('Påminnelser är på',list?`Nästa för ${p.name}: ${upcoming(list,Date.now())}`:'',`on-${Date.now()}`);
}
let checked=Date.now();
function remind(){
  const now=Date.now();
  for(const p of D.programs){
    const time=reminding(p)&&due(times(p.remind)??[],checked,now);
    if(!time)continue;
    const show=()=>{const at=D.programs.indexOf(p);if(open||at<0)return;pick(at);$('toast').hidden=true;render();$('start').focus()};
    notify('Dags för '+p.name,'Klicka för att öppna programmet.',`${p.id}-${new Date(now).toDateString()}-${time}`,show);
    notice('Dags för '+p.name,show,'Öppna',true);
    if(D.sound&&!open&&ac?.state==='running')ping();
  }
  checked=now;
  showNext();
}
const reminder=setInterval(remind,15000);
$('edit').addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;
  const {s,a,k}=b.dataset;
  if(s){const o=obj(b.dataset.i),v=o[k],big=!WHOLE.includes(k)&&(s>0?v>=10:v>10);
    let n=v+s*(big?5:1);if(v===.5&&s>0)n=1;o[k]=clean(k,n);$(k+'-'+b.dataset.i).value=sv(o[k]);return summary()}
  const i=+b.dataset.i,M=S.mods;
  if(b.dataset.p){pick(+b.dataset.p);render();$('programs').children[D.open].focus();return}
  if(b.id==='remindme')return toggleRemind();
  if(b.id==='testsound'){audio();if(ac)ping();return}
  if(b.id==='new'||b.id==='copyprogram'){
    D.programs.push(program(b.id==='new'?{name:next('Program',D.programs),mods:[{name:'Block 1',reps:10,work:10,rest:10}]}:{...structuredClone(S),id:program().id,remind:{...S.remind,on:false},name:`${S.name} kopia`.slice(0,40)}));
    pick(D.programs.length-1);render();$('name-all').focus();return}
  if(a==='up')[M[i-1],M[i]]=[M[i],M[i-1]];
  else if(a==='down')[M[i+1],M[i]]=[M[i],M[i+1]];
  else if(a==='copy')M.splice(i+1,0,{...M[i],name:/^Block \d+$/.test(M[i].name)?next('Block',M):M[i].name});
  else if(a==='del'){const [m]=M.splice(i,1);notice('Blocket togs bort',()=>M.splice(i,0,m))}
  else if(b.id==='delprogram'){const at=D.open,[p]=D.programs.splice(at,1);pick(at);notice('Programmet togs bort',()=>{D.programs.splice(at,0,p);pick(at)})}
  else if(b.id==='undo'){gone?.();gone=null;$('toast').hidden=true}
  else if(b.id==='add')M.push({name:next('Block',M),reps:10,work:10,rest:10});
  else if(b.id==='addrest')M.push({type:'rest',name:'Vila',rest:30});
  else if(b.id==='sound')D.sound=!D.sound;
  else if(b.id==='start')return start(0,true);
  else return;
  render();
  if(b.id==='add')$('reps-'+(M.length-1)).focus();if(b.id==='addrest')$('rest-'+(M.length-1)).focus();
});

// Sound: cues are scheduled ahead on the audio clock so short intervals stay tight
let ac,bus;
function audio(){try{ac??=new (window.AudioContext||window.webkitAudioContext)();ac.resume()?.catch?.(()=>{})}catch{}}
function hush(){try{bus?.disconnect()}catch{}bus=null}
function beep(at,f,d,vol=.5){
  if(!bus){bus=ac.createGain();bus.connect(ac.destination)}
  const o=ac.createOscillator(),g=ac.createGain();o.type='square';o.frequency.value=f;
  g.gain.setValueAtTime(.0001,at);g.gain.linearRampToValueAtTime(vol*.5,at+.005);
  g.gain.setValueAtTime(vol*.5,at+d-.02);g.gain.linearRampToValueAtTime(.0001,at+d);
  o.connect(g).connect(bus);o.start(at);o.stop(at+d+.01);
}
const TONE={work:[1046,.22],rest:[523,.22],tick:[784,.07,.3],done:[1318,.7]};

let W,cues,ci,base=0,t0=0,on=false,open=false,lock=null;
const pos=()=>on?base+(performance.now()-t0)/1000:base;
const segAt=p=>{let a=0,b=W.segs.length-1;while(a<b){const m=(a+b+1)>>1;W.segs[m].t<=p+1e-6?a=m:b=m-1}return a};
async function wake(){try{if(on&&!lock){lock=await navigator.wakeLock.request('screen');lock.addEventListener('release',()=>lock=null);if(!on)lock?.release()}}catch{}}
function start(p,play){
  W=build();cues=[];
  for(const s of W.segs){if(s.k!=='ready')cues.push([s.t,s.k]);if(s.d>=5)for(const n of[3,2,1])cues.push([s.t+s.d-n,'tick'])}
  cues.push([W.total,'done']);cues.sort((a,b)=>a[0]-b[0]);
  $('strip2').innerHTML=strip();open=true;$('run').hidden=false;$('edit').hidden=true;
  seek(p);if(play){resume();$('pause').focus()}else draw();
}
function seek(p){hush();base=Math.min(Math.max(0,p),W.total);t0=performance.now();ci=cues.findIndex(c=>c[0]>=base-1e-6);if(ci<0)ci=cues.length;draw()}
function resume(){if(D.sound)audio();if(base>=W.total)seek(0);t0=performance.now();on=true;wake();tick()}
function halt(){base=Math.min(pos(),W.total);on=false;seek(base);lock?.release().catch(()=>{});draw()}
function close(){on=false;hush();lock?.release().catch(()=>{});open=false;$('run').hidden=true;$('edit').hidden=false;$('start').focus()}
function tick(){
  if(!on)return;const p=pos();
  while(ci<cues.length&&cues[ci][0]<p+2){
    const [t,k]=cues[ci];
    if(D.sound){if(ac?.state!=='running'&&t>p-.1)break;
      if(ac?.state==='running'&&t>p-.1)beep(Math.max(ac.currentTime+.005,ac.currentTime+t-p),...TONE[k])}
    ci++}
  if(p>=W.total){base=W.total;on=false;lock?.release().catch(()=>{})}
  draw();
}
function draw(){
  if(!open)return;const p=Math.min(pos(),W.total),done=p>=W.total,i=segAt(p),s=W.segs[i],n=W.segs[i+1],m=S.mods[s.m];
  const set=(id,v)=>{const e=$(id);if(e.textContent!==v)e.textContent=v};
  $('run').dataset.k=done?'done':s.k;
  set('phase',done?'Passet är klart':s.k==='ready'?'Gör dig redo':s.k==='work'?'Arbete':'Vila');
  set('where',m.name+(!isRest(m)&&num(S.mods.length)>1?`, ${num(s.m)} av ${num(S.mods.length)}`:'')+(S.rounds>1?`, varv ${s.round} av ${S.rounds}`:''));
  set('big',done?'Klar':String(Math.max(1,Math.ceil(s.t+s.d-p-1e-3))));
  set('rep',done||isRest(m)?'':`Rep ${s.r} av ${m.reps}`);
  set('next',done?'':n?`Härnäst: ${n.k==='work'?'arbete':'vila'} ${sec(n.d)}${n.k==='work'&&n.m!==s.m?', '+S.mods[n.m].name:''}`:'Sista delen');
  set('left',done?`${fmt(W.total-S.ready)} avklarat`:`${fmt(W.total-p)} kvar`);
  set('pause',done?'Kör igen':on?'Pausa':'Fortsätt');set('stop',done?'Ändra':'Stoppa');
  $('skip').disabled=done;
  $('mark').style.left=Math.max(0,(p-S.ready)/(W.total-S.ready))*100+'%';
}
const ticker=setInterval(tick,100);
(function frame(){if(on)draw();frameId=requestAnimationFrame(frame)})();
const toggle=()=>on?halt():resume();
const skip=()=>{const n=W.segs[segAt(pos())+1];seek(n?n.t:W.total);if(!n)on=false;tick()};
const back=()=>{const p=pos(),i=segAt(p),s=W.segs[i];seek(p-s.t>1||!i||p>=W.total?s.t:W.segs[i-1].t);tick()};
$('pause').onclick=toggle;$('stop').onclick=close;$('skip').onclick=skip;$('back').onclick=back;
// Listeners outside the component are removed through this signal. They see the host as e.target,
// so the real target has to come from composedPath().
const leave=new AbortController(),{signal}=leave,target=e=>e.composedPath()[0];
addEventListener('keydown',e=>{if(!open||e.repeat)return;
  if(e.code==='Space'&&(target(e).tagName!=='BUTTON'||target(e).id==='pause')){e.preventDefault();toggle()}
  else if(e.key==='ArrowRight')skip();else if(e.key==='ArrowLeft')back();else if(e.key==='Escape')close()},{signal});
addEventListener('keyup',e=>{if(open&&e.code==='Space'&&target(e).id==='pause')e.preventDefault()},{signal});
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&on){if(D.sound)audio();wake()}},{signal});

const read=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{return null}};
function load(){
  const saved=read(KEY),old=read(OLD);
  if(saved?.programs?.length){D={...D,...saved,programs:saved.programs.map(program)};pick(D.open)}
  // Before programs there was one workout. It becomes the first program, and the old save is left as it was
  else if(good(old)){const {sound=true,...o}=migrate({rounds:1,...old});D={programs:[program(o)],open:0,sound};pick(0)}
  nameAll();
}
load();
// Another tab saved something: use that, so that this tab does not overwrite it later
addEventListener('storage',e=>{if(e.key===KEY&&!open){load();render()}},{signal});
render();

return ()=>{
  on=false;hush();leave.abort();clearInterval(ticker);clearInterval(reminder);cancelAnimationFrame(frameId);clearTimeout(toastT);
  lock?.release().catch(()=>{});ac?.close().catch(()=>{});
};
}

customElements.define('interval-timer', class extends HTMLElement {
  connectedCallback() { this.unmount = mount(this.shadowRoot ?? this.attachShadow({ mode: 'open' })); }
  disconnectedCallback() { this.unmount?.(); }
});
