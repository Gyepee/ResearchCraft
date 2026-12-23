'use strict';
// ABYSS Station 스킨. 연구 내용은 여기 적지 않는다. /api/state와 /api/station에서만 받는다.
const $=id=>document.getElementById(id);
const panel=$('panel'), inside=$('inside'), tip=$('tip');
// 고정 화면. 연구동 이름은 campus.json에서 받아 더한다.
const labs={
 Rover:['로봇개','Station guide'],
 Nereid:['네리드','NEREID'],
 Hypotheses:['연구 질문','Hypotheses'],
 Research:['연구 현황','Research'],
 Archive:['기록 보관소','Archive'],
 Station:['기지 둘러보기','Station']
};
let folders=[],places={},stationName='ABYSS';
// 건물(data-place)·메뉴 이름 → 열 화면. 비어 있는 건물은 undefined.
const target=place=>labs[place]?place:places[place];
function register(d){
 for(const f of folders)delete labs[f];
 folders=d.departments.map(x=>x.folder);
 for(const x of d.departments)labs[x.folder]=[x.label,x.folder,x.role];
 places=d.places;stationName=d.name;document.title=d.name+' · Station';
 for(const node of document.querySelectorAll('[data-place]')){
  const id=target(node.dataset.place);
  node.setAttribute('aria-label',id?labs[id][0]:'비어 있는 연구동');
 }
}
const labels={needs_review:'검토 필요',handled:'처리 대기',resolved:'처리 완료',complete:'생성 완료'};
let stack=[],snapshot,request,hover,focusTarget,serial=0;
function element(tag,text,cls){
 const node=document.createElement(tag);node.textContent=text;
 if(cls)node.className=cls;
 return node;
}
function add(tag,text,cls){inside.append(element(tag,text,cls));}
function entry(title,caption,click){
 const b=element('button','','entry'),line=element('span','');
 if(caption)line.append(element('small',caption));
 line.append(document.createTextNode(title));b.append(line);b.onclick=click;inside.append(b);
}
async function load(force=false){
 if(request)return request;
 if(!force&&snapshot&&Date.now()-snapshot.when<30000)return snapshot;
 request=(async()=>{
   const r=await fetch('/api/state',{cache:'no-store'});
   if(!r.ok)throw Error();
   const state=await r.json();
   if(!Array.isArray(state.cards))throw Error();
   const b=await fetch('/api/station',{headers:{'X-Campus-Token':state.token},cache:'no-store'});
   if(!b.ok)throw Error();
   const data=await b.json();
   register(data);
   snapshot={...data,token:state.token,cards:state.cards,errors:state.card_errors,when:Date.now()};
   return snapshot;
 })();
 try{return await request;}finally{request=null;}
}
function stamp(d){return d.at.slice(11,19)+' 서버 시각';}
function hideTip(){hover=null;tip.hidden=true;}
const fmt=n=>n==null?'—':n.toLocaleString('ko-KR',{maximumFractionDigits:1});
let sampling;
function activeResource(){
 return !document.hidden && snapshot?.slurm&&(hover?.dataset.place==='server'||(panel.open&&stack.at(-1)?.id===places.server));
}
function summary(d){
 const normal=d.rows.filter(r=>r.qos===d.job.qos),running=normal.filter(r=>r.state==='RUNNING');
 const allocated=normal.filter(r=>r.state!=='PENDING');
 const pending=normal.filter(r=>r.state==='PENDING');
 const sum=(rows,key)=>rows.reduce((s,r)=>s+r[key],0);
 const limit=d.limits;
 const known=allocated.every(r=>r.cpu!=null&&r.ram!=null&&['RUNNING','COMPLETING','CONFIGURING'].includes(r.state));
 const cpu=known?sum(allocated,'cpu'):null,ram=known?sum(allocated,'ram'):null;
 const spare=limit&&known?Math.max(0,Math.floor(Math.min((limit.cpu-cpu)/d.job.job_cpu,(limit.ram-ram)/d.job.job_ram_gib,
    limit.jobs==null?Infinity:limit.jobs-allocated.length,limit.submits==null?Infinity:limit.submits-normal.length))):null;
 const measured=running.filter(r=>r.cores!=null);
 return {running,pending,cpu,ram,spare,limit,measured,cores:sum(measured,'cores'),rss:sum(measured,'rss'),
  text:d.job.qos+' · 실행 '+running.length+'건 / 대기 '+pending.length+'건\nCPU '+fmt(cpu)+' / '+fmt(limit?.cpu)+'개 · RAM '+fmt(ram)+' / '+fmt(limit?.ram)+' GiB\n한도상 추가 '+fmt(spare)+'건 · '+d.job.job_cpu+' CPU + '+d.job.job_ram_gib+' GiB'};
}
function resourcePanel(m,d){
 const frag=document.createDocumentFragment(),row=(t,s,c)=>frag.append(element(t,s,c));
 const {running,pending,cpu,ram,limit,measured,cores,rss,spare}=m;
 const other=d.rows.length-running.length-pending.length;
 row('small','SLURM   /   '+d.job.qos+'     ·     '+stamp(d)+'     ·     30초 간격');
 row('h2','실행 '+running.length+'건　대기 '+pending.length+'건'+(other?'　기타 상태·QoS '+other+'건':''));
 const stats=element('div','','gauges');
 for(const [name,value,max,unit] of [['CPU',cpu,limit?.cpu,'개'],['RAM',ram,limit?.ram,' GiB']]){
   const g=element('div','');
   g.append(element('small',name+' 할당량'),element('strong',fmt(value)+' / '+fmt(max)+unit));
   if(max&&value!=null){
    const bar=element('progress','');bar.max=max;bar.value=value;bar.setAttribute('aria-label',name+' 할당률');
    g.append(bar,element('small',fmt(value/max*100)+'%  ·  남은 한도 '+fmt(Math.max(0,max-value))+unit));
   }
   stats.append(g);
 }
 frag.append(stats);
 row('h2','실측 · 배치 단계 '+measured.length+' / '+running.length+'건');
 if(measured.length){
   const recent=measured.filter(r=>r.recent!=null);
   if(recent.length){
     const dt=Math.max(...recent.map(r=>r.interval));
     row('p','최근 약 '+fmt(dt)+'초 CPU 추정 · '+fmt(recent.reduce((n,r)=>n+r.recent,0))+'코어 / 할당 '+fmt(recent.reduce((n,r)=>n+r.cpu,0))+'개 ('+recent.length+'건)');
   }else row('p','다음 표본부터 최근 구간 CPU 사용량을 추정합니다.','muted');
   row('p','작업 시작 후 평균 CPU 합계 '+fmt(cores)+'코어  ·  최근 RSS 합계 '+fmt(rss)+' GiB');
   row('p','Slurm .batch 표본 기준입니다. CPU는 구간 평균이며 집계 시차가 있습니다.','muted');
 }else row('p','실측 자료가 없습니다.','muted');
 row('h2',spare==null?'추가 실행 여유 확인 불가':'같은 규격으로 최대 '+fmt(spare)+'건 추가 할당 가능');
 row('p','작업당 '+d.job.job_cpu+' CPU · '+d.job.job_ram_gib+' GiB · '+d.job.partition+' 노드 1대 기준');
 if(limit&&cpu!=null&&ram!=null)row('p','CPU 기준 '+fmt(Math.floor((limit.cpu-cpu)/d.job.job_cpu))+'건 · 메모리 기준 '+fmt(Math.floor((limit.ram-ram)/d.job.job_ram_gib))+'건','muted');
 row('p','규격에 맞는 유휴 노드 '+fmt(d.idle)+'대 · 현재 대기 작업은 계산에서 제외합니다. 예약과 우선순위에 따라 실제 시작 시점은 달라집니다.','muted');
 row('p',!limit?'제출 한도 조회 실패':limit.submits==null?'조회된 사용자별 제출 건수 제한이 없어 정확한 추가 제출 건수는 알 수 없습니다.':'제출 한도 '+fmt(limit.submits)+'건 · 실행 및 대기 포함','muted');
 return frag;
}
async function refreshResources(){
 if(!activeResource())return;
 if(!sampling)sampling=(async()=>{
   const state=snapshot||await load();
   const r=await fetch('/api/station/resources',{headers:{'X-Campus-Token':state.token},cache:'no-store'});
   if(!r.ok){if(r.status===403)snapshot=null;throw Error();}
   return r.json();
 })().finally(()=>{sampling=null;});
 let d;
 try{d=await sampling;}catch{d=null;}
 if(!activeResource())return;
 const m=d?.rows?summary(d):null;
 const failure='Slurm 조회 실패 · 현황을 다시 확인해 주세요.';
 if(hover?.dataset.place==='server'){
   tip.textContent=m?m.text+'\n'+stamp(d)+' · 클릭해서 실측 보기':failure;
   position(hover);
 }
 const host=$('resources');
 if(host&&panel.open){
   host.replaceChildren(m?resourcePanel(m,d):element('p',failure));
   $('time').textContent=d?stamp(d):'조회 실패';
 }
}
setInterval(refreshResources,30000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshResources();});
const drafts=new Map(),saving=new Set();
const words={approve:'승인',hold:'보류',comment:'의견',reject:'반려'};
const word=k=>words[k]||k;
function handoff(cards){
 const b=element('button',cards.length===1?'인계문 복사':'처리 대기 '+cards.length+'건 인계문 복사');
 inside.append(b);
 b.onclick=async()=>{
  const text=[stationName+' · 원본 카드의 최신 판과 판단을 확인하세요. 승인 범위에서만 진행하세요. 보류·반려·의견은 실행하지 마세요.',
    ...cards.map(x=>[x.key,x.revision,x.department,x.title,word(x.decision.decision),x.decision.note,...(x.review?.reasons||[])].join('\n'))].join('\n\n');
  try{await navigator.clipboard.writeText(text);b.textContent='복사 완료';}
  catch{b.replaceWith(element('pre',text));}
 };
}
function vote(c,d){
 const key=c.key+'@'+c.revision;
 const form=element('form','');form.id='vote';
 const input=element('textarea','');input.rows=2;input.required=true;input.maxLength=4000;
 input.placeholder='판단 근거 또는 수정 요청을 적어 주세요';input.setAttribute('aria-label','판단 근거');
 input.value=drafts.get(key)||'';input.oninput=()=>drafts.set(key,input.value);
 const choices=element('div',''),msg=element('small','판단을 기록합니다. 분석은 자동으로 시작되지 않습니다.');
 msg.setAttribute('role','status');
 for(const action of new Set([...(c.review?.actions||[]),'comment'])){
   const b=element('button',word(action));b.value=action;b.disabled=saving.has(key);choices.append(b);
 }
 form.append(input,choices,msg);inside.append(form);
 form.onsubmit=async e=>{
   e.preventDefault();
   const note=input.value.trim(),decision=e.submitter?.value;
   if(!note){msg.textContent='판단 근거를 한 줄 적어 주세요.';input.focus();return;}
   if(!decision||saving.has(key))return;
   saving.add(key);msg.textContent='저장 중…';input.readOnly=true;
   for(const b of choices.children)b.disabled=true;
   try{
    const r=await fetch('/api/decision',{method:'POST',headers:{'Content-Type':'application/json','X-Campus-Token':d.token},
      body:JSON.stringify({items:[{key:c.key,revision:c.revision}],decision,note})});
    if(!r.ok){msg.textContent=r.status===409?'카드 근거가 변경됐어요. 현황 갱신 후 다시 검토해 주세요.':'저장 실패 · '+await r.text();return;}
    drafts.delete(key);snapshot=null;
    const updated=await load(true);
    if(!form.isConnected||!panel.open)return;
    form.replaceWith(element('p',word(decision)+' 저장 완료 · 처리 대기','muted'));
    const current=updated.cards.find(x=>x.key===c.key&&x.decision);
    if(current)handoff([current]);
    const next=updated.cards.find(x=>x.state==='needs_review'&&x.key!==c.key);
    if(next)entry('다음 안건 · '+cardTitle(next),'Command',()=>{stack.pop();go('card',next);});
   }catch{msg.textContent='저장 여부를 현황 갱신으로 확인하세요.';}
   finally{saving.delete(key);}
 };
}
function position(node){
 const a=node.getBoundingClientRect(),b=$('world').getBoundingClientRect();
 const width=tip.offsetWidth;
 tip.style.left=Math.max(width/2+3,Math.min(b.width-width/2-3,a.left-b.left+a.width/2))+'px';
 tip.style.top=Math.max(tip.offsetHeight+3,a.top-b.top-8)+'px';
}
function point(node,place){
 if(panel.open)return;
 hover=node;
 const id=target(place),live=place==='server'&&snapshot?.slurm;
 tip.textContent=live?labs[id][0]+' · 조회 중…':id?labs[id][0]+' · '+labs[id][1]:snapshot?'비어 있는 연구동':'기지 기록을 읽고 있어요…';
 tip.hidden=false;position(node);
 if(live)refreshResources();
}
function visit(place){go(target(place)||'Vacant',{title:'비어 있는 연구동'});}
function go(id,record=null){
 hideTip();
 if(!panel.open){focusTarget=document.activeElement;panel.showModal();}
 else stack.at(-1).scroll=inside.scrollTop;
 stack.push({id,record,scroll:0});draw();
}
const cardTitle=c=>c.title||c.review?.issue||c.tool;
function showTask(t){go('report',t);}
function showCard(c){go('card',c);}
function taskRows(tasks){
 if(!tasks.length)add('p','연결된 보고서가 없습니다.','muted');
 for(const t of tasks)entry(t.title,'T'+t.id+'  /  '+(labs[t.dept]?.[0]||t.dept||'담당 미정')+(t.body?'':' · 확인 불가'),()=>showTask(t));
}
function cardRows(cards){
 if(!cards.length)add('p','이 목록은 비어 있어요.','muted');
 for(const c of cards)entry(cardTitle(c),[c.identity.subject_id,labels[c.state],labs[c.department]?.[0]||c.department].join(' · '),()=>showCard(c));
}
function content(id,record,d){
 const agenda=[...d.cards].sort((a,b)=>a.identity.subject_id.localeCompare(b.identity.subject_id));
 const waiting=agenda.filter(c=>c.state==='needs_review');
 if(d.errors?.length)add('p','일부 카드를 읽지 못했습니다. 관리 콘솔에서 확인하세요.','muted');
 const nodes=portfolio(d,agenda);
 const keys=[...nodes.keys()];
 if(id==='node')return nodeView(d,nodes,record.title);
 if(id==='index')return linked(nodes,keys);
 if(id==='card'){
   const c=d.cards.find(x=>x.key===record.key);
   if(!c){add('p','이 카드의 현재 상태를 확인할 수 없습니다.');return;}
   add('p',labels[c.state]+' · '+(labs[c.department]?.[0]||c.department),'muted');
   for(const line of [...(c.review?.reasons||[]),...(c.summary||[]).map(x=>[x.label,x.value,x.unit].filter(v=>v!=null&&v!=='').join(' ')),...(c.details||[])])add('p',line);
   if(c.figure_url){const f=element('img','','figure');f.src=c.figure_url;f.alt=cardTitle(c);inside.append(f);}
   for(const l of c.link_urls||[]){const a=element('a',l.label+' ↗','entry');a.href=l.url;a.target='_blank';a.rel='noopener';inside.append(a);}
   if(c.evidence_changed?.length)add('p','카드를 쓴 뒤 근거가 바뀌었습니다. 카드를 다시 쓴 뒤 판단하세요 · '+c.evidence_changed.join(', '),'muted');
   if(c.decision)add('p','저장된 판단 · '+word(c.decision.decision)+' · '+c.decision.note);
   linked(nodes,[c.identity.subject_id]);
   if(c.parameters?.tasks)taskRows(d.reports.filter(t=>String(c.parameters.tasks).split(' ').includes(t.id)));
   if(c.state==='needs_review'){if(!c.evidence_changed?.length)vote(c,d);}
   else if(c.state==='handled'&&c.decision)handoff([c]);
 }else if(id==='report'){
   const t=d.reports.find(x=>x.id===record.id);
   linked(nodes,['T'+t.id]);
   add('p',t.file,'muted');add('pre',t.body||'보고서를 읽지 못했습니다.');
 }else if(id===places.headquarters){
   add('p','검토할 안건을 고르면 제안 범위와 관련 보고서를 볼 수 있어요.');
   cardRows(waiting);
   const handled=agenda.filter(c=>c.state==='handled');
   if(handled.length){add('h2','판단 후 처리 대기');handoff(handled);cardRows(handled);}
 }else if(id===places.server){
   const consoleLink=element('a','⚙ 관리 콘솔 ↗','entry');consoleLink.href='/classic';inside.append(consoleLink);
   if(d.slurm){const host=element('section','자원 확인 중…');host.id='resources';inside.append(host);refreshResources();}
   entry('연구 기록 색인','Index',()=>go('index',{title:'연구 색인'}));
   const own=agenda.filter(c=>c.department===id);
   if(own.length){add('h2','카드');cardRows(own);}
   taskRows(d.reports.filter(t=>t.dept===id));
 }else if(id==='Hypotheses'){
   questionList(d,nodes);
 }else if(id==='question'){
   questionView(d,nodes,record.title);
 }else if(id==='Nereid'){
   briefing(d,nodes,waiting);
 }else if(id==='Archive'){
   entry('연구 질문','Questions',()=>go('Hypotheses'));
   entry('연구 기록 전체 보기 · '+nodes.size,'INDEX',()=>go('index',{title:'연구 색인'}));
   add('h2','판단 기록');cardRows(d.cards.filter(c=>c.decision));
   add('h2','보고서');taskRows(d.reports);
 }else if(id==='Research'){
   for(const key of folders){
     const count=d.reports.filter(t=>t.dept===key).length;
     entry(labs[key][0],labs[key][1]+(count?' · 보고서 '+count+'건':''),()=>go(key));
   }
 }else{
   if(labs[id][2])add('p',labs[id][2]);
   linked(nodes,keys.filter(k=>!k.startsWith('D')&&departments(nodes.get(k),d).includes(id)));
   const related=agenda.filter(c=>c.department===id);
   if(related.length){add('h2','연구 안건');cardRows(related);}
   add('h2','담당 보고서');taskRows(d.reports.filter(t=>t.dept===id));
 }
}
async function draw(force=false){
 const n=++serial,{id,record,scroll}=stack.at(-1);
 panel.className=id==='Nereid'?'broadcast':'';
 const [name,label]=labs[id]||[record.title,id==='card'?'Command':'Research log'];
 $('heading').textContent=name;$('eyebrow').textContent=stationName+'  /  '+label.toUpperCase();
 $('back').hidden=stack.length<2;$('close').focus({preventScroll:true});
 inside.replaceChildren();$('time').textContent='';
 if(id==='Vacant'){
   add('p','아직 이 건물을 쓰는 연구동이 없어요. campus.json에 모듈 연구동을 등록하면 자동으로 입주합니다.');return;
 }
 if((id==='Station'||id==='Rover')&&!folders.length){
   try{await load();}catch{}
   if(n!==serial)return;
 }
 if(id==='Station'||id==='Rover'){
   add('p',id==='Rover'?'삐빅! 같이 기지를 둘러볼까요?':'연구동을 누르면 자료가 열립니다. Esc로 복귀할 수 있어요.');
   for(const key of folders)entry(labs[key][0],labs[key][1],()=>go(key));
   return;
 }
 if(id==='Nereid')greeting('기지 기록을 읽고 있어요…');else add('p','기지 기록을 읽고 있어요…');
 try{
   const d=await load(force);if(n!==serial)return;
   inside.replaceChildren();$('time').textContent=stamp(d);
   content(id,record,d);inside.scrollTop=scroll;
 }catch{if(n===serial)inside.textContent='기록을 불러오지 못했습니다. 현황 갱신을 눌러 다시 확인해 주세요.';}
}
$('close').onclick=()=>panel.close();
$('back').onclick=()=>{stack.pop();draw();};
$('refresh').onclick=()=>draw(true);
panel.onclose=()=>{serial++;stack=[];focusTarget?.focus({preventScroll:true});hideTip();};
panel.onclick=e=>{
 const b=panel.getBoundingClientRect();
 if(e.target===panel&&(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom))panel.close();
};
for(const node of document.querySelectorAll('[data-place]')){
 const id=node.dataset.place;
 node.setAttribute('role','button');node.setAttribute('tabindex','0');node.setAttribute('aria-label',labs[id]?.[0]||id);
 node.onpointerenter=e=>{if(e.pointerType!=='touch')point(node,id);};
 node.onfocus=()=>point(node,id);node.onblur=node.onpointerleave=hideTip;
 node.onclick=()=>visit(id);
 node.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();visit(id);}};
}
for(const [id,x,y,w,h] of [['Nereid',1360,14,297,389],['Station',1365,423,287,71],['headquarters',1365,505,287,72],['Hypotheses',1365,587,287,72],['Research',1365,670,287,70],['Archive',1365,752,287,72]]){
 const b=element('button','');b.setAttribute('aria-label',labs[id]?.[1]||'Command');b.onclick=()=>visit(id);
 Object.assign(b.style,{left:x/16.72+'%',top:y/9.41+'%',width:w/16.72+'%',height:h/9.41+'%'});
 document.querySelector('nav').append(b);
}
for(const [id,name] of [['headquarters','중앙 부처'],['server','전산시설'],['Nereid','네리드'],['Hypotheses','연구 질문'],['Research','연구 현황'],['Archive','기록 보관소']]){
 const b=element('button',name);b.onclick=()=>visit(id);$('small').append(b);
}
window.addEventListener('resize',hideTip);

// Build both directions from one curated link. Review status always comes from native cards.
function portfolio(d,agenda){
 const nodes=new Map();
 for(const h of d.hypotheses||[])nodes.set(h.hypothesis_id,{
   id:h.hypothesis_id,title:h.statement,kind:h.status,h,links:'',source:h.source});
 for(const r of d.portfolio||[])nodes.set(r.id,{...r});
 for(const r of nodes.values()){
   r.near=new Set();
   if(r.id.startsWith('D')){
     r.card=agenda.find(c=>c.identity.subject_id===r.id);
     r.kind=labels[r.card?.state]||'카드 확인 필요';
     if(r.card)r.title=cardTitle(r.card);
   }
   if(r.id.startsWith('T'))r.task=d.reports.find(t=>t.id===r.id.slice(1));
 }
 for(const r of nodes.values())for(const k of (r.links||'').split(/\s+/)){
   if(nodes.has(k)){r.near.add(k);nodes.get(k).near.add(r.id);}
 }
 return nodes;
}
function linked(nodes,ids){
 for(const [prefix,name] of Object.entries({H:'가설',N:'연구자 메모',E:'근거와 한계',T:'연구 작업',D:'판단',A:'연구 자산',L:'문헌과 자료'})){
   const list=[...ids].filter(k=>k.startsWith(prefix)&&nodes.has(k)).sort();
   if(!list.length)continue;
   add('h2',name+' · '+list.length);
   for(const k of list){
     const r=nodes.get(k);
     entry(r.title,k+'  /  '+r.kind,()=>go('node',{title:k}));
   }
 }
}
function nodeView(d,nodes,k){
 const r=nodes.get(k);
 if(!r)return add('p','현재 색인에서 찾지 못했어요.');
 for(const q of d.questions||[])if(q.link===k)questionEntry(q,d,nodes);
 add('p',r.kind,'muted');add('p',r.title);
 if(r.h){
   for(const [key,name] of [['prediction','예측'],['rejected_if','반증 조건'],['protocol_ids','프로토콜']])
     if(r.h[key]){add('h2',name);add('p',r.h[key]);}
 }
 if(r.card)cardRows([r.card]);
 if(r.task)taskRows([r.task]);
 if(r.source?.startsWith('https://doi.')){
   const a=element('a','원문 열기 ↗');a.href=r.source;a.target='_blank';a.rel='noopener noreferrer';inside.append(a);
 }else if(r.source&&r.source!=='-')add('p',r.source,'muted');
 if(k.startsWith('H')){focusLinks(d,nodes,r);evidencePanel(d,nodes,k);}
 const events=(d.history||[]).filter(e=>e.id===k);
 if(events.length)add('h2','논의 이력');
 for(const e of events){add('p',e.date+' · '+e.event,'muted');add('p',e.detail);}
 linked(nodes,r.near);
 for(const dept of departments(r,d))if(labs[dept])entry(labs[dept][0],'담당 연구동',()=>go(dept));
}
function departments(r,d){
 if(r.h)return (r.h.departments||'').split('|').filter(Boolean);
 const dept=r.task?.dept||r.card?.department;
 if(dept)return [dept];
 return [...new Set([...r.near].flatMap(k=>d.hypotheses?.find(h=>h.hypothesis_id===k)?.departments?.split('|').filter(Boolean)||[]))];
}

const ranks={high:'높음',medium:'중간',low:'낮음',parked:'보류'};
function rank(d,q){
 const p=d.priorities?.[q.id];
 return Object.hasOwn(ranks,p)?p:q.priority;
}
function questionEntry(q,d,nodes){
 const ids=[...(nodes.get(q.link)?.near||[])];
 const count=p=>ids.filter(x=>x.startsWith(p)).length;
 const summary=q.id+' · '+ranks[rank(d,q)]+' · 작업 '+count('T')+' · 근거 '+count('E')+' · 메모 '+count('N');
 entry(q.ko,summary,()=>go('question',{title:q.id}));
}
function questionList(d,nodes){
 if(!d.questions?.length){
   add('p','아직 질문 표가 없어 등록된 가설을 보여 드려요.','muted');
   linked(nodes,[...nodes.keys()].filter(k=>k.startsWith('H')));
   if(!d.hypotheses?.length)add('p','등록된 가설이 없습니다.');
   return;
 }
 add('p','질문을 열어 가능한 설명을 비교하고 우선순위를 조정하세요.','muted');
 for(const [key,name] of Object.entries(ranks)){
   const group=d.questions.filter(q=>rank(d,q)===key);
   if(!group.length)continue;
   add('h2',(key==='parked'?'장기 연구 아이디어': '우선순위 '+name)+' · '+group.length);
   for(const q of group)questionEntry(q,d,nodes);
 }
}
function questionView(d,nodes,id){
 const q=d.questions?.find(x=>x.id===id);
 if(!q)return add('p','질문을 찾지 못했습니다.');
 const r=nodes.get(q.link);
 add('h2',q.ko);add('p',q.en,'muted');
 const saved=d.priorities?.[id]||null;
 const msg=element('p',saved&&saved!=='reset'?'내 우선순위':'제안된 우선순위','muted');
 msg.setAttribute('role','status');
 const row=element('div','','priority');
 inside.append(msg,row);
 for(const [key,label] of Object.entries({...ranks,reset:'제안값 복원'})){
   const b=element('button',label);
   b.setAttribute('aria-pressed',String(key===rank(d,q)));
   row.append(b);
   b.onclick=async()=>{
     for(const btn of row.children)btn.disabled=true;
     msg.textContent='저장 중…';
     try{
       const res=await fetch('/api/priority',{method:'POST',headers:{'Content-Type':'application/json','X-Campus-Token':d.token},
         body:JSON.stringify({id,priority:key,previous:saved})});
       if(!res.ok)throw Error();
       d.priorities=await res.json();
       snapshot=d;
       if(row.isConnected)draw();
     }catch{
       msg.textContent='저장하지 못했습니다. 현황 갱신 후 다시 확인하세요.';
       for(const btn of row.children)btn.disabled=false;
     }
   };
 }
 if(q.voice&&q.voice!=='-'){add('h2','연구자의 말');add('p','“'+q.voice+'”');}
 if(!r)return add('p','연결된 기록을 찾지 못했습니다.');
 add('h2',r.h?'검토 중인 가설':'장기 아이디어');
 entry(r.title,q.link+' · '+r.kind,()=>go('node',{title:q.link}));
 focusLinks(d,nodes,r);
 if(q.alternative){add('h2','함께 검토할 설명');add('p',q.alternative);}
 evidencePanel(d,nodes,q.link);
 for(const e of d.history||[])if(e.id===q.link)add('p',e.date+' · '+e.detail,'muted');
 linked(nodes,r.near);
}

function evidencePanel(d,nodes,h){
 const context=d.context?.find(r=>r.id===h);
 add('h2','근거 검토 · '+h);
 const rows=(d.assessments||[]).filter(r=>r.hypothesis===h);
 const replaced=new Set(rows.map(r=>r.supersedes));
 const current=rows.filter(r=>!replaced.has(r.record));
 const titles={supports:'지지',challenges:'반대',mixed:'혼재',limitation:'한계',context:'배경',unreviewed:'검토 전',withdrawn:'평가 철회'};
 if(!current.some(r=>['supports','challenges','mixed'].includes(r.relation)))
   add('p','직접 지지하거나 반박하는 것으로 평가한 근거가 아직 없어요.','muted');
 function item(r){
   const src=nodes.get(r.source);
   const label=[titles[r.relation],r.record,r.source,r.date].join(' · ');
   if(src)entry(src.title,label,()=>go('node',{title:r.source}));
   else add('p',label+' · 출처 연결 확인 필요');
   add('p',(r.locator==='-'?'':r.locator+' · ')+r.limit,'muted');
 }
 for(const rel of Object.keys(titles))for(const r of current)if(r.relation===rel)item(r);
 const old=rows.filter(r=>replaced.has(r.record));
 if(old.length){add('h2','이전 평가 · 현재 집계 제외');old.forEach(item);}
 if(context?.gap){add('h2','아직 모르는 점');add('p',context.gap);}
 if(context?.next){add('h2','다음 작업 제안');add('p',context.next);}
 add('h2','에이전트 인계');
 const docs=places.headquarters+'/docs/';
 const cmd=h+'를 이어서 검토해 줘. '+docs+'research_hypotheses.csv, '+docs+'hypothesis_evidence.tsv, '+docs+'hypothesis_context.tsv에서 '+h+' 행을 먼저 읽고, 제안된 작업은 승인 전에 실행하지 마.';
 const b=element('button','인계문 복사','entry');
 b.onclick=async()=>{try{await navigator.clipboard.writeText(cmd);b.textContent='복사했어요';}
 catch{b.textContent='아래 글을 직접 복사하세요';}};
 inside.append(b);add('pre',cmd);
}

function greeting(message){
 const hero=element('section','','transmission'),copy=element('div');
 const face=element('div','','portrait');
 copy.append(element('small','✦  NEREID  /  STATION LINK'),element('strong',snapshot?.greeting||'어서 와요!'),element('div',message));
 hero.append(face,copy);inside.append(hero);
}
function briefing(d,nodes,waiting){
 const qs=d.questions||[], parked=qs.filter(q=>rank(d,q)==='parked').length;
 greeting('연구 질문과 기지 소식을 모아 왔어요.');
 const bar=element('div','','totals');
 for(const [name,n,to] of [['연구 질문',d.questions?qs.length-parked:'–','Hypotheses'],['보류',d.questions?parked:'–','Hypotheses'],['안건 검토 대기',waiting.length,places.headquarters]]){
   const b=element('button');
   b.append(element('strong',String(n).padStart(2,'0')),element('span',name));
   b.onclick=()=>go(to);bar.append(b);
 }
 inside.append(bar);
 const grid=element('div','','channels');
 function channel(code,title,value,click){
   const b=element('button');b.append(element('small',code+'  ↗'),element('strong',title),element('span',value));
   b.onclick=click;grid.append(b);
 }
 if(d.slurm)channel('SLURM','전산시설','자원과 대기열',()=>go(places.server));
 for(const t of d.reports.slice(d.slurm?-1:-2))channel('T'+t.id+'  /  REPORT',t.title,labs[t.dept]?.[0]||'보고서',()=>showTask(t));
 inside.append(grid);
 const last=d.history?.at(-1);
 const q=qs.find(x=>x.link===last?.id);
 if(q)entry(q.ko,'최근 논의  /  '+q.id+'  ·  '+last.date,()=>go('question',{title:q.id}));
 const exit=element('button','기지로 돌아가기   ▸','landing');exit.onclick=()=>panel.close();inside.append(exit);
}
function focusLinks(d,nodes,r){
 const block=element('section','','focusLinks');
 block.append(element('small',r.id+'  /  가설과 근거에 연결된 기록'));
 const lanes=element('div','','lanes');
 for(const [kind,name] of [['N','연구자 메모'],['L','문헌·자료'],['E','근거'],['T','작업'],['A','연구 자산'],['D','판단']]){
   const group=element('div');
   group.append(element('span',name));
   const ids=new Set([...r.near].filter(k=>k.startsWith(kind)));
   if(kind==='L'||kind==='A')for(const e of r.near){
     if(e.startsWith('E'))for(const x of nodes.get(e).near)if(x.startsWith(kind))ids.add(x);
   }
   if(kind==='L'||kind==='E')for(const a of d.assessments||[]){
     if(a.hypothesis===r.id&&a.source.startsWith(kind)&&nodes.has(a.source))ids.add(a.source);
   }
   for(const k of [...ids].sort()){
     const b=element('button',k);
     b.title=nodes.get(k).title;b.onclick=()=>go('node',{title:k});group.append(b);
   }
   if(!ids.size)group.append(element('span','—'));
   lanes.append(group);
 }
 block.append(lanes);inside.append(block);
}
if(typeof window.setTimeout==='function'){
 const startup=()=>{
   if(!serial&&!panel.open&&!document.hidden)go('Nereid');
 };
 window.addEventListener('load',()=>{
   if(!serial)load().catch(()=>{});
   window.setTimeout(startup,1000);
 },{once:true});
}
