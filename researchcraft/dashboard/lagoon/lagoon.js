'use strict';
// 석호 연구 도시 지도(ResearchCraft — Jisoo Jung). 부처·관계·상태는 바깥에서 받고, 그림과 배치만 맡는다.
//   Lagoon.mount(자리, api) → {update({departments, edges}), check()}
//   api 필수: base(그림 주소) root load save open reviews complete cards cardsCommand / 선택: homes(부처별 처음 자리) edge alarm buildSteps
//   departments: {id, name, kind(central·dashboard·module), status, review, handled, complete, answered(선택), running, facts:[[이름, 값]]}
// 좌표 단위는 지도 폭·높이에 대한 %. 건물의 x·y는 바닥 가운데, w는 폭이다.
window.Lagoon=(()=>{
const RATIO=1672/941;
const defaults={buildings:{},
 decor:[['bridge_stone',46,82,17],['bridge_glass',64,32.5,9],['robot_dog',34,41,4.6],['robot_scientist_tablet',54,37,3.6],['robot_scientist_map',19,86.5,3.5],['robot_scientist_sample',79,84,3.6],
  ['yacht',55,62,8.5,1],['gondola_left',29,58,8.5,1],['gondola_right',93,46,8,1],['jellyfish',62,49,2.8,1],['dolphin_captain',48,97,8,1]],
 plans:[]};
// 역할별 기본 자리. 모듈은 등록 순서대로 앉고, 다 차면 LOOKS 건물로 빈 광장을 찾는다.
const HOMES={central:[{x:43,y:35,w:20,look:'headquarters_gold_dome'}],dashboard:[{x:10,y:57,w:8,look:'control_tower'}],
 module:[{x:26,y:82,w:15,look:'library_tile_roof'},{x:75,y:66,w:12.5,look:'laboratory_cell_dome'},{x:69,y:85,w:11.5,look:'maze_garden'},{x:75,y:29,w:10,look:'observatory_telescope'},{x:88,y:75,w:11.5,look:'hologram_theatre'},
  {x:12.5,y:81,w:10,look:'processing_arsenal'},{x:25,y:31,w:10.5,look:'archive_book_roof'},{x:85.5,y:32,w:8,look:'inspection_lens'}]};
const LOOKS={lab_hourglass:'모래시계',lab_moon:'초승달',lab_leaf:'금빛 잎',lab_sundial:'해시계',lab_lyre:'리라',lab_helix:'이중나선'};
// 건물을 지을 수 있는 광장(타원)
const PLAZAS=[[37.5,31,23,17.5],[79.8,29,13.5,8.5],[10,55.5,7.2,5.8],[21.3,79,17,11.5],[76,74,20,18]];
const el=(tag,text='',cls='')=>{const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n};
const clone=v=>JSON.parse(JSON.stringify(v));
const onPlaza=s=>PLAZAS.some(([x,y,a,b])=>((s.x-x)/a)**2+((s.y-y)/b)**2<=1);
const collide=(a,b)=>Math.abs(a.x-b.x)<(a.w+b.w)*.36&&Math.abs(a.y-b.y)<(a.w+b.w)*.27;

function mount(host,api){
 const art=n=>`${api.base}/art/${n}.webp`;
 host.classList.add('lg');host.replaceChildren();
 const scroll=el('div','','lg-scroll'),sea=el('div','','lg-sea'),bar=el('div','','lg-bar'),tip=el('div','','lg-tip');tip.hidden=true;
 sea.style.backgroundImage=`url(${art('lagoon_sunset')})`;scroll.append(sea);const quick=el('div','','lg-quick');quick.setAttribute('aria-label','연구동 바로가기');host.append(scroll,quick,bar);
 const face=new Image();face.src=art('secretary_robot');face.alt='';
 const say=el('div','','lg-say'),line=el('p');line.setAttribute('role','status');say.append(el('b','비서'),line);
 const acts=el('div','','lg-acts');bar.append(face,say,acts);
 const dialog=el('dialog','','lg-dialog'),dhead=el('header'),dname=el('h2'),dclose=el('button','닫기'),body=el('div','','lg-body');
 dhead.append(dname,dclose);dialog.append(dhead,body);document.body.append(dialog);dclose.onclick=()=>dialog.close();
 const first=()=>({...clone(defaults),buildings:clone(api.homes||{})});
 let data=null,layout=first(),editing=false,before=null,pieces=new Map();
 const show=name=>{dname.textContent=name;body.replaceChildren();if(!dialog.open)dialog.showModal()};
 const put=(tag,text,cls)=>{const n=el(tag,text,cls);body.append(n);return n};
 const button=(text,fn,cls)=>{const b=el('button',text,cls);b.type='button';b.onclick=fn;return b};
 const title=id=>data.departments.find(d=>d.id===id)?.name||layout.plans.find(p=>p.id===id)?.name||id;

 // 등록됐지만 배치에 없는 부처는 빈 광장에 자동으로 놓는다.
 function spot(w){for(const[x,y,a,b]of[PLAZAS[4],PLAZAS[0],PLAZAS[3],PLAZAS[1],PLAZAS[2]])for(let dy=.85;dy>=-.6;dy-=.12)for(let dx=-.8;dx<=.8;dx+=.1){const s={x:x+dx*a,y:y+dy*b,w};if(onPlaza(s)&&!all().some(([,o])=>collide(s,o)))return s}return null}
 // 광장이 차면 조금씩 작은 크기로 자리를 찾는다.
 function site(){for(const w of[8.5,7.5,6.5,5.5]){const s=spot(w);if(s)return s}return null}
 const all=()=>[...data.departments.map(d=>[d.id,layout.buildings[d.id]]).filter(e=>e[1]),...layout.plans.map(p=>[p.id,p])];
 function home(kind){return(HOMES[kind]||HOMES.module).find(h=>!all().some(([,o])=>o.look===h.look||collide(h,o)))}
 function settle(){const homeless=[];for(const d of data.departments)if(!layout.buildings[d.id]){const plan=layout.plans.find(p=>p.id===d.id),keys=Object.keys(LOOKS),s=plan||home(d.kind)||site();
   if(!s){homeless.push(d.name);continue}layout.plans=layout.plans.filter(p=>p.id!==d.id);layout.buildings[d.id]={x:s.x,y:s.y,w:s.w,look:s.look||keys[[...d.id].reduce((h,c)=>h+c.charCodeAt(0),0)%keys.length]}}return homeless}

 function piece(s,look,cls){const b=el('button','','lg-piece '+cls);b.type='button';const img=new Image();img.src=art(look);img.alt='';b.append(img);move(b,s);return b}
 function move(b,s){Object.assign(b.style,{left:s.x+'%',top:s.y+'%',width:s.w+'%',zIndex:Math.round(s.y*90)+10})}
 function place(n,x,y){n.style.left=x+'%';n.style.top=y+'%';sea.append(n)}

 // 항로: 건물 발치끼리 잇고, 다른 건물을 가장 적게 가리는 휜 길을 고른다.
 function route(a,b){const ax=a.x*RATIO,bx=b.x*RATIO,mx=(ax+bx)/2,my=(a.y+b.y)/2,len=Math.hypot(bx-ax,b.y-a.y)||1,nx=-(b.y-a.y)/len,ny=(bx-ax)/len;let best;
  for(const k of[5,-5,12,-12,20,-20,30,-30,42,-42,55,-55]){const cx=mx+nx*k,cy=my+ny*k;let cost=Math.abs(k)*.08;const pts=[];
   for(let i=0;i<=40;i++){const t=i/40,u=1-t,x=(u*u*ax+2*u*t*cx+t*t*bx)/RATIO,y=u*u*a.y+2*u*t*cy+t*t*b.y;pts.push([x,y]);if(x<2||x>98||y<9||y>97)cost+=5;
    for(const[,o]of all())if(o!==a&&o!==b&&Math.abs(x-o.x)<o.w*.5&&y<o.y+5&&y>o.y-o.w*1.5)cost+=1}
   if(!best||cost<best.cost)best={cost,pts,d:`M${a.x*16.72} ${a.y*9.41}Q${cx/RATIO*16.72} ${cy*9.41} ${b.x*16.72} ${b.y*9.41}`}}
  return best}
 function lines(){
  sea.querySelectorAll('.lg-lines,.lg-count').forEach(n=>n.remove());
  const at=Object.fromEntries(all()),ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('class','lg-lines');svg.setAttribute('viewBox','0 0 1672 941');svg.setAttribute('aria-hidden','true');
  const add=(tag,attrs,parent=svg)=>{const n=document.createElementNS(ns,tag);for(const k in attrs)n.setAttribute(k,attrs[k]);parent.append(n);return n};
  const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const edges=[...data.edges,...layout.plans.filter(p=>p.from).map(p=>({from:p.from,to:p.id,reference:true,label:'계획'}))];
  edges.forEach((e,i)=>{const a=at[e.from],b=at[e.to];if(!a||!b)return;const r=route(a,b),box=add('g',{class:'lg-edge'});box.dataset.ends=e.from+' '+e.to;add('path',{d:r.d,class:'lg-under'},box);add('path',{d:r.d,class:e.reference?'lg-ref':'lg-flow'},box);
   if(!e.reference&&!still)for(let k=0;k<2;k++){const g=add('g',{},box);add('rect',{x:-7,y:-7,width:14,height:14,fill:'#0b1f38'},g);add('rect',{x:-5,y:-5,width:10,height:10,fill:'#5ff0e4'},g);add('rect',{x:-5,y:-5,width:5,height:5,fill:'#eaffff'},g);add('animateMotion',{path:r.d,dur:'9s',begin:`-${i*1.3+k*4.5}s`,repeatCount:'indefinite'},g)}
   if(e.count!=null){const n=e.count>0&&api.edge?button('',()=>api.edge(e)):el('span');n.className='lg-count';n.dataset.ends=e.from+' '+e.to;n.textContent=`${e.label} ${e.count}`;n.title=e.detail||'';place(n,...r.pts[20])}});
  sea.prepend(svg)}

 function draw(){
  const focus=document.activeElement?.dataset?.building;sea.replaceChildren(tip);pieces=new Map();
  layout.decor.forEach(([look,x,y,w,float],i)=>{const s={x,y,w},b=piece(s,look,'lg-decor'+(float?' lg-float':''));b.tabIndex=-1;b.setAttribute('aria-hidden','true');if(look.startsWith('bridge'))b.style.zIndex=5;if(editing)drag(b,s,()=>{layout.decor[i][1]=s.x;layout.decor[i][2]=s.y},()=>true);else b.style.pointerEvents='none';sea.append(b)});
  for(const d of data.departments){const s=layout.buildings[d.id];if(!s)continue;const b=piece(s,s.look,'lg-base'+(d.running?' lg-float':''));b.prepend(el('span','','lg-shadow'));b.dataset.building=d.id;b.setAttribute('aria-label',`${d.name}, ${d.status}`);
   plate(d.name,d.status,s,d.kind==='central'?'head':'');if(d.review&&!editing){const n=button(String(d.review),()=>api.reviews(d.id),'lg-badge');n.title=n.ariaLabel=`${d.name} 검토 필요 ${d.review}건`;place(n,s.x+s.w*.42,s.y-s.w*1.25)}
   if(d.answered&&!editing){const n=button(String(d.answered),()=>api.reviews(d.id,'needs_user'),'lg-badge mine');n.title=n.ariaLabel=`${d.name} 내 확인 대기 ${d.answered}건`;place(n,s.x+s.w*.42,s.y-s.w*(d.review?.9:1.25))}
   if(api.alarm&&!editing&&d.review>=10){const f=el('span','','lg-alarm');f.innerHTML=api.alarm(d.review);f.style.width=s.w*.42+'%';place(f,s.x-s.w*.2,s.y-s.w*1.02)}
   if(editing)drag(b,s,()=>{},()=>fits(d.id,s));else{b.onclick=()=>{tip.hidden=true;api.open(d.id)};b.onmouseenter=b.onfocus=()=>hint(d,s);b.onmouseleave=b.onblur=()=>{tip.hidden=true;focusOn('')}}sea.append(b);pieces.set(d.id,b)}
  for(const p of layout.plans){const b=piece(p,p.look,'lg-base lg-plan');b.setAttribute('aria-label',p.name+' 건설 계획');plate(p.name,'건설 계획',p,'plan');if(editing)drag(b,p,()=>{},()=>fits(p.id,p));else b.onclick=()=>planCard(p);sea.append(b)}
  lines();if(focus&&!editing)pieces.get(focus)?.focus({preventScroll:true});tip.hidden=true}
 function plate(name,sub,s,cls){const n=el('div',name,'lg-plate '+cls);n.append(el('small',sub));place(n,s.x,s.y)}
 function focusOn(id){sea.classList.toggle('lg-focus',!!id);sea.querySelectorAll('[data-ends]').forEach(n=>n.classList.toggle('on',!!id&&n.dataset.ends.split(' ').includes(id)))}
 function hint(d,s){focusOn(d.id);tip.replaceChildren(el('b',d.name),el('small',d.id));
  for(const[k,v]of d.facts){const row=el('div','','lg-fact');row.append(el('span',k),el('span',v));tip.append(row)}
  for(const[k,rows]of[['들어옴',data.edges.filter(e=>e.to===d.id).map(e=>title(e.from))],['나감',data.edges.filter(e=>e.from===d.id).map(e=>title(e.to))]])if(rows.length){const row=el('div','','lg-fact');row.append(el('span',k),el('span',rows.join(', ')));tip.append(row)}tip.hidden=false;
  // 지도 밖으로 나가지 않게 건물 옆에 둔다
  const W=sea.clientWidth,Hh=sea.clientHeight,w=tip.offsetWidth,h=tip.offsetHeight,right=(s.x+s.w/2)*W/100+10,left=(s.x-s.w/2)*W/100-10-w;
  tip.style.left=(right+w<W-6?right:Math.max(6,left))+'px';tip.style.top=Math.max(6,Math.min(Hh-h-6,s.y*Hh/100-h))+'px'}
 const fits=(id,s)=>onPlaza(s)&&!all().some(([o,t])=>o!==id&&collide(s,t));
 function drag(b,s,done,valid){let from=null;
  b.onpointerdown=e=>{if(e.button)return;e.preventDefault();b.setPointerCapture(e.pointerId);from={x:s.x,y:s.y,px:e.clientX,py:e.clientY}};
  b.onpointermove=e=>{if(!from)return;s.x=Math.min(98,Math.max(2,from.x+(e.clientX-from.px)*100/sea.clientWidth));s.y=Math.min(99,Math.max(10,from.y+(e.clientY-from.py)*100/sea.clientHeight));move(b,s);const ok=valid();b.classList.toggle('ok',ok);b.classList.toggle('bad',!ok)};
  b.onpointerup=b.onpointercancel=e=>{if(!from)return;if(e.type==='pointercancel'||!valid()){s.x=from.x;s.y=from.y;line.textContent='그 자리에는 놓을 수 없어 제자리로 돌려놨어요. 광장 위의 빈 곳에 놓아 주세요.'}else done();from=null;draw()}}

 function talk(){const sum=k=>data.departments.reduce((n,d)=>n+(d[k]||0),0);
  line.textContent=editing?'건물을 끌어 옮겨 보세요. 초록이면 놓을 수 있고 빨강이면 안 돼요.\n옮기는 것은 지도 위 자리뿐이고 실제 폴더는 그대로입니다.':`내 차례: 새로 검토할 카드 ${sum('review')}장${data.departments.some(d=>d.answered!=null)?`, 에이전트가 답한 카드 ${sum('answered')}장`:''}. 에이전트에게 넘길 카드는 ${sum('handled')}장이에요.\n건물에 마우스를 올리면 요약이, 누르면 연구동 상세가 열립니다.`;
  acts.replaceChildren(...(editing?[button('저장',store,'go'),button('취소',()=>{layout=before;editing=false;render()}),button('처음 배치로',()=>{layout={...first(),plans:layout.plans};settle();render()})]
   :[button('브리핑',brief,'go'),button('에이전트에게 맡기기',()=>assign()),button('새 연구동 짓기',build),button('배치 바꾸기',()=>{before=clone(layout);editing=true;render()})]))}
 function render(){host.classList.toggle('lg-editing',editing);draw();talk();quick.replaceChildren(...data.departments.map(d=>button(d.name+(d.review?' '+d.review:''),()=>api.open(d.id))))}
 async function store(){try{await api.save(layout);editing=false;render();line.textContent='저장했어요. 다른 기기에서도 같은 배치로 보입니다.'}catch(e){line.textContent='저장하지 못했어요: '+e.message}}

 function field(name,node){const l=el('label',name);node.id='lg-f'+body.childElementCount;l.htmlFor=node.id;body.append(l,node);return node}
 function picker(value){const s=el('select');for(const d of data.departments)s.add(new Option(`${d.name} (${d.id})`,d.id));if(value)s.value=value;return s}
 function request(text){body.querySelector('.lg-out')?.remove();const box=put('div','','lg-out'),area=el('textarea');area.rows=11;area.value=text;area.setAttribute('aria-label','에이전트에게 보낼 요청');const note=el('span');note.setAttribute('role','status');const row=el('div','','lg-row');
  row.append(button('복사하기',async()=>{try{await navigator.clipboard.writeText(area.value);note.textContent='복사했습니다. 에이전트 대화에 붙여 넣으세요.'}catch{area.select();note.textContent='선택된 글을 직접 복사하세요.'}},'go'),note);box.append(el('label','에이전트에게 보낼 요청'),area,row);box.scrollIntoView({block:'nearest'})}
 function brief(){show('비서 브리핑');const top=put('div','','lg-hello'),i=new Image(),t=el('div');i.src=art('secretary_robot');i.alt='';t.append(el('strong','어서 오세요!'),el('div','연구동에서 온 소식을 모아 왔어요.'));top.append(i,t);
  const sum=k=>data.departments.reduce((n,d)=>n+(d[k]||0),0),totals=put('div','','lg-totals'),list=put('div');
  const open=(key,mode,label)=>{for(const b of totals.children)b.setAttribute('aria-pressed',b.dataset.key===key);const rows=data.departments.filter(d=>d[key]).sort((a,b)=>b[key]-a[key]);list.replaceChildren(el('h3',label));if(!rows.length)list.append(el('p','지금은 없습니다.'));
   for(const d of rows){const b=button('',()=>{dialog.close();mode==='complete'?api.complete(d.id):api.reviews(d.id,mode)},'lg-entry');b.append(el('span',d.name),el('b',d[key]+'건'));list.append(b)}
   if(key==='handled'&&rows.length)list.append(button('에이전트에게 맡기기',()=>assign(rows[0].id),'go'))};
  const kinds=[['review','needs','검토 필요'],['answered','needs_user','내 확인 대기'],['handled','handled','처리 대기'],['complete','complete','생성 완료']].filter(([k])=>data.departments.some(d=>d[k]!=null));
  for(const[k,m,l]of kinds){const b=button('',()=>open(k,m,l));b.dataset.key=k;b.append(el('strong',String(sum(k)).padStart(2,'0')),el('span',l));totals.append(b)}open(...(kinds.find(([k])=>sum(k))||kinds[0]))}
 function assign(first){show('에이전트에게 맡기기');put('p','요청문을 만들어 드립니다. 에이전트가 저절로 시작되지는 않아요.');
  const who=field('맡을 연구동',picker(first||[...data.departments].sort((a,b)=>(b.handled||0)-(a.handled||0))[0]?.id)),work=field('할 일',el('textarea'));work.rows=3;work.placeholder='비워 두면 처리 대기 카드를 판단대로 처리해 달라고 씁니다';
  const l=el('label','','inline'),c=el('input');c.type='checkbox';c.checked=true;l.append(c,' 처리 대기 카드를 함께 넘기기');body.append(l);const row=put('div','','lg-row'),err=el('span','','lg-err');err.setAttribute('role','status');
  row.append(button('요청 만들기',async()=>{err.textContent='';let cards=[];if(c.checked)try{err.textContent='카드를 읽는 중';cards=(await api.cards()).filter(k=>k.department===who.value);err.textContent=''}catch(e){err.textContent='카드를 읽지 못했습니다: '+e.message;return}
   if(!work.value.trim()&&!cards.length){err.textContent='넘길 카드가 없습니다. 할 일을 적어 주세요.';return}
   const out=[`[연구단지 요청] ${title(who.value)} (${who.value})`,`작업 위치: ${api.root}/${who.value}`,'',`할 일: ${work.value.trim()||'아래 처리 대기 카드를 내 판단대로 처리해 줘.'}`];
   if(cards.length){out.push('',`처리 대기 카드 ${cards.length}장:`);for(const k of cards.slice(0,20))out.push(`- ${k.name}`,`  문제: ${(k.problem||[]).slice(0,3).join('; ')}`,`  내 판단: ${k.decision}`,`  판단 키: ${k.key}`);if(cards.length>20)out.push(`나머지 ${cards.length-20}장: ${api.cardsCommand(who.value)}`)}
   out.push('','루트 AGENTS.md와 이 부처의 AGENTS.md를 먼저 읽어 줘. 이 요청에 없는 외부 쓰기는 먼저 물어봐 줘.');request(out.join('\n'))},'go'),err)}
 function planText(p){return[`[연구동 건설 요청] ${p.name} (${p.id})`,`위치: ${api.root}/${p.id}`,`하는 일: ${p.role}`,`자료를 받는 곳: ${p.from?`${title(p.from)} (${p.from})`:'없음'}`,'',...(api.buildSteps||['루트 AGENTS.md의 새 부처 규칙을 읽고, 역할과 입출력에서 불명확한 점을 먼저 나에게 물어봐 줘.','내 확인을 받은 뒤 폴더와 README.md·AGENTS.md를 만들고, 대시보드의 부처 목록과 관계망에 등록해 줘.'])].join('\n')}
 function build(){show('새 연구동 짓기');put('p','지도에 「건설 계획」으로 놓습니다. 실제 폴더는 에이전트에게 요청해 확인을 거친 뒤 만들어집니다.');
  const id=field('폴더 이름 (영문, 대문자로 시작)',el('input')),name=field('화면 이름',el('input')),role=field('하는 일 한 줄',el('input')),from=field('자료를 받는 곳',picker(data.departments.find(d=>d.kind==='module')?.id));from.add(new Option('아직 모름',''));id.placeholder='예: NewAnalysis';put('label','건물 모습');const looks=put('div','','lg-looks');let look=Object.keys(LOOKS).find(k=>!all().some(([,s])=>s.look===k))||'lab_moon';
  const paint=()=>looks.replaceChildren(...Object.entries(LOOKS).map(([k,t])=>{const b=button('',()=>{look=k;paint()}),i=new Image();i.src=art(k);i.alt='';b.append(i,t);b.setAttribute('aria-pressed',k===look);return b}));paint();
  const row=put('div','','lg-row'),err=el('span','','lg-err');err.setAttribute('role','status');row.append(button('지도에 놓기',async()=>{const f=id.value.trim();err.textContent=!/^[A-Z][A-Za-z0-9]{1,40}$/.test(f)?'폴더 이름은 대문자로 시작하는 영문·숫자여야 합니다.':all().some(([k])=>k===f)?'이미 있는 이름입니다.':!name.value.trim()||!role.value.trim()?'화면 이름과 하는 일을 적어 주세요.':'';if(err.textContent)return;
   const s=site();if(!s){err.textContent='빈 광장이 없습니다. 배치를 바꿔 자리를 만들어 주세요.';return}const p={id:f,name:name.value.trim().slice(0,40),role:role.value.trim().slice(0,200),from:from.value,look,...s};layout.plans.push(p);try{await api.save(layout);render();planCard(p)}catch(e){layout.plans.pop();err.textContent='저장하지 못했습니다: '+e.message}},'go'),err)}
 function planCard(p){show(p.name+' · 건설 계획');put('p',p.role);put('p','아직 실제 폴더는 없습니다. 아래 요청을 에이전트에게 보내면 건설을 시작할 수 있어요.');request(planText(p));const row=put('div','','lg-row');row.append(button('계획 지우기',async()=>{const old=layout.plans;layout.plans=old.filter(x=>x!==p);try{await api.save(layout);dialog.close();render()}catch(e){layout.plans=old;row.append(el('span','지우지 못했습니다: '+e.message,'lg-err'))}}))}

 let ready=api.load().then(saved=>{if(saved)layout={...first(),...saved}}).catch(e=>{line.textContent='저장된 배치를 읽지 못해 처음 배치로 보여 드려요: '+e.message});
 return{async update(next){await ready;data=next;if(editing)return;const lost=settle();render();if(lost.length)line.textContent='빈 광장이 없어 지도에 놓지 못한 연구동: '+lost.join(', ')},
  check(){const bad=all().filter(([id,s])=>!fits(id,s)).map(([id])=>id);return bad}};
}
return{mount};
})();
