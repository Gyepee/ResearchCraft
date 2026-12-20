// 연구단지 그림: 픽셀 건물·검토 불꽃·풍경·길·잔디 무늬.
// 원본: 실험실 연구단지 DataGovernance/src/research_campus/campus.js의 building·reviewFire·campusLandscape·campusRoads.
// 줄을 고치지 않고 그대로 옮긴다. 실험실 그림이 바뀌면 같은 함수만 다시 옮겨 커밋한다(researchcraft/docs/rules_skeleton_lending.md).
function building(color){
 // 2:1 아이소메트릭 큐브 픽셀아트(한 칸 2px, 폭 32칸). 지붕=부처 색, 벽=테마 크림색, 양면 창문 3×2, 오른쪽 면에 문.
 const P=2.3,X0=-133,Y0=-64,H=13,line='#4f5f63',wallL='#f6f1df',wallR='#ddd5bd',glass='#92bec8',glassDark='#7aa6b2',sill='#ffffff',door='#547780';
 const r=(c,row,h,f,o)=>`<rect x="${X0+c*P}" y="${Y0+row*P}" width="${P}" height="${h*P}" fill="${f}"${o?` opacity="${o}"`:''}/>`;
 const winL=[2,3,6,7,10,11],winR=[4,5,8,9,12,13],doorR=[8,9];
 let g='';
 for(let c=0;c<32;c++){
  const left=c<16,k=left?c>>1:(31-c)>>1,edge=c===0||c===31;
  const top=7-k,face=9+k,wx=left?c:c-16;
  g+=r(c,top-1,1,line)+r(c,top,face-top,color);                                   // 지붕 윤곽·지붕
  if(c>1&&c<30)g+=r(c,top+1,face-top-2,'#ffffff','.22');                         // 지붕 안쪽 밝은 면
  g+=r(c,face-1,1,line)+r(c,face,H,edge?line:left?wallL:wallR)+r(c,face+H,1,line); // 처마선·벽·바닥선
  if(edge)continue;
  const wins=left?winL:winR,g1=left?glass:glassDark;
  if(wins.includes(wx)){g+=r(c,face+2,3,g1)+r(c,face+5,1,sill,'.8');if(!(!left&&doorR.includes(wx)))g+=r(c,face+8,3,g1)+r(c,face+11,1,sill,'.8')}
  if(!left&&doorR.includes(wx))g+=r(c,face+8,H-8,door);                            // 문
 }
 return `<g class="building-pixel" shape-rendering="crispEdges" aria-hidden="true">${g}</g>`;
}
function reviewFire(count){
 if(count<10)return '';
 return `<g class="review-fire" transform="translate(-96,-24)" aria-hidden="true">${[[-19,-11,.8],[0,-17,1],[19,-10,.75]].map(([x,y,scale],index)=>`<g transform="translate(${x},${y}) scale(${scale})"><g class="pixel-flame flame-${index}"><path d="M-11 0V-9H-7V-17H-3V-26H1V-30H5V-18H9V-11H13V0H9V5H-7V0Z" fill="#e87435"/><path d="M-7 0V-8H-3V-15H1V-20H5V-8H9V0H5V4H-3V0Z" fill="#ffbf52"/><path d="M-3 0V-6H1V-12H5V0H1V3H-3Z" fill="#fff0a1"/></g></g>`).join('')}</g>`;
}
function campusLandscape(){
 const trees=[[1120,95],[1240,70],[1200,165],[1420,90],[40,230],[40,440],[140,760],[300,735],[90,850],[470,690],[500,810],[940,860],[1420,860]];
 return `<g aria-hidden="true"><rect width="1440" height="900" fill="#e6edda"/><rect width="1440" height="900" fill="url(#pixel-grass)"/><path d="M200 840h64v6H200zm9 7h5v9h-5zm42 0h5v9h-5z" fill="#b0a186"/>${trees.map(([x,y])=>`<g transform="translate(${x},${y})" class="landscape-tree"><ellipse cx="0" cy="16" rx="16" ry="5" fill="#c7d7b7"/><path d="M-3 0H3V17H-3Z" fill="#9e8262"/><path d="M-13 -19H-7V-26H7V-19H14V-5H7V2H-7V-5H-13Z" fill="#89af79"/><path d="M-8 -18H-3V-22H6V-17H10V-9H2V-5H-8Z" fill="#a2c38e"/></g>`).join('')}</g>`;
}
function campusRoads(edges){return `<g aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">${edges.map(e=>`<path d="${e.path}" stroke="#d5d9bd" stroke-width="32"/>`).join('')}${edges.map(e=>`<path d="${e.path}" stroke="#f0e7ce" stroke-width="24"/>`).join('')}</g>`}
const campusDefs=()=>`${[['flow-head','#5f8b8b'],['reference-head','#8d9b9d'],['pending-head','#bd8b3c']].map(([id,color])=>`<marker id="${id}" viewBox="0 0 9 9" refX="8" refY="4.5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1L8 4.5L1 8" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>`).join('')}<pattern id="pixel-grass" width="76" height="62" patternUnits="userSpaceOnUse"><path d="M8 12h4v-3h3v7H8zM49 37h3v-4h3v7h-6z" fill="#9fbd86" opacity=".22"/><rect x="30" y="53" width="5" height="3" fill="#c4d4ac" opacity=".4"/><rect x="62" y="8" width="3" height="3" fill="#f5f1d8" opacity=".6"/></pattern>`;
const reviewBubble=d=>`M-22-17H22V-13H26V15H22V19H-7V23H-17V19H-22V15H-26V-13H-22Z`;
