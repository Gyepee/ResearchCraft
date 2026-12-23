// 화면 흐름 시험(브라우저 없이). 켜 둔 대시보드에서 자료를 읽기만 한다: node test_station.js [포트]
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const base='http://127.0.0.1:'+(process.argv[2]||8780);
class El{
 constructor(){this.style={};this.children=[];this.dataset={};}
 append(...n){this.children.push(...n);}
 replaceChildren(...n){this.children=n;}
 setAttribute(){}focus(){}showModal(){this.open=true;}close(){this.open=false;this.onclose?.();}
 get text(){return (this.textContent||'')+this.children.map(n=>n.text??n).join('');}
}
(async()=>{
 const html=await (await fetch(base+'/station')).text();
 for(const m of html.matchAll(/(?:src|href)="(\/[^"]+)"/g))assert.equal((await fetch(base+m[1])).status,200,m[1]);
 const els={},get=k=>els[k]??=new El();
 const nodes=[...html.matchAll(/data-place="(\w+)"/g)].map(m=>{const e=new El();e.dataset.place=m[1];return e;});
 const ctx=vm.createContext({fetch:(u,o)=>fetch(base+u,o),console,setInterval(){},
  document:{getElementById:get,createElement:()=>new El(),createDocumentFragment:()=>new El(),createTextNode:t=>t,
   querySelectorAll:()=>nodes,querySelector:get,addEventListener(){}},window:{addEventListener(){}}});
 vm.runInContext(fs.readFileSync(__dirname+'/station.js','utf8'),ctx);
 const run=code=>vm.runInContext(code,ctx);
 const settle=async()=>{for(let i=0;i<100&&(i<2||/읽고 있어요/.test(get('inside').text));i++)await new Promise(r=>setTimeout(r,20));
  assert.doesNotMatch(get('inside').text,/불러오지 못|undefined|\[object/);};
 const seen=[];
 async function crawl(depth,path){                       // 두 단계까지 모든 항목을 눌러 본다
  const n=get('inside').children.filter(e=>e.onclick&&e.className==='entry').length;
  for(let i=0;depth&&i<n;i++){
   const b=get('inside').children.filter(e=>e.onclick&&e.className==='entry')[i];
   if(/인계문/.test(b.text))continue;
   const name=path+' > '+b.text;b.onclick();
   try{await settle();}catch(e){throw Error(name+'\n'+e.message);}
   seen.push(name);await crawl(depth-1,name);
   run('stack.pop();draw()');await settle();
  }
 }
 const targets=nodes.map(x=>x.dataset.place).concat('Nereid','Station','Hypotheses','Research','Archive');
 assert.equal(nodes.length,7);
 for(const t of targets){
  run(`panel.close();visit(${JSON.stringify(t)})`);await settle();
  assert.ok(get('heading').textContent,t);await crawl(2,t);
 }
 console.log('통과: 화면 '+targets.length+'곳, 항목 '+seen.length+'개');
})().catch(e=>{console.error(e);process.exitCode=1;});
