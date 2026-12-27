// The map on the home page: the history of the camp, paddled one decade at a time across John F. Lewis's old map.
// scripts/site/map/draw.py makes the pictures and MAP, the list of what stood where and when. map/stories.json has what
// opens when a building, a flag or the crest is clicked: TALES. build.py puts it all into index.html.
const LEGS=['Lake Saint-Joseph','A lake of its own','War and after','Everything changes','Towards a hundred','The green camp'];
// id, name on the map, leg, what happened; then where the stop is.
const STOPS=[
['before-1894','Pre-Kanawana',0,'The put-in. The Montreal YMCA has no camp yet, only boys, a city summer and an idea.',[2600,150]],
['kanawana-in-the-1890s','1890s',0,'In 1894 a party of 23 goes camping at Lake Saint-Joseph. Four years later the YMCA buys two of the islands.',[2965,165]],
['kanawana-in-the-1900s','1900s',0,'Tents, a club house, a wharf, and a bridge called the Suez.',[3060,382]],
['kanawana-in-the-1910s','1910s',1,'Everything is carried to a new lake at Saint-Sauveur, and the lake is given a name: Kanawana.',[2655,1660]],
['kanawana-in-the-1920s','1920s',1,'A new dining hall, a Council Ring, and an election won with pillows.',[2420,1755]],
['kanawana-in-the-1930s','1930s',1,'Lean years, carved torches, a camp newspaper, and eleven days of rain.',[2150,1500]],
['kanawana-in-the-1940s','1940s',2,'The Chief goes to war. Evacuated boys come to camp, and the youngest go on strike.',[1790,1170]],
['kanawana-in-the-1950s','1950s',2,'The Long House opens on the waterfront, and the Voyageurs set out.',[1470,1270]],
['kanawana-in-the-1960s','1960s',3,'Seven boys paddle to Ottawa for the country\u2019s birthday. A year later, girls come to camp.',[1190,1190]],
['kanawana-in-the-1970s','1970s',3,'The first all-female canoe trip, water pistols full of paint, and Stuart McLean on staff.',[960,1470]],
['kanawana-in-the-1980s','1980s',4,'Two brothers take their turns as director, 6,500 posters go out in the mail, and there is acid rain.',[385,1690]],
['kanawana-in-the-1990s','1990s',4,'The camp turns a hundred, and then splits its top job in two.',[1375,985]],
['kanawana-in-the-2000s','2000s',5,'The green shift begins, and the first Pip Award goes to the man who wrote the camp song.',[1540,860]],
['kanawana-in-the-2010s','2010s',5,'Twelve new cabins, and a 120th birthday.',[1760,905]],
['kanawana-in-the-2020s','2020s',5,'Two silent summers, and then the gates open again.',[1950,1085]],
['kanawana-today','Now',5,'The take-out. Pull up the canoe and see what a summer is like today.',[2222,1190]]];
// The way between the stops: extra points after each stop, by its number
const VIA={0:[[2800,130]],1:[[3070,200],[3110,290]],2:[[3040,560],[3010,760],[2985,1150],[2900,1560],[2760,1655]],3:[[2560,1790]],4:[[2290,1640]],5:[[2030,1390],[1900,1235]],6:[[1690,1170],[1580,1200]],7:[[1330,1240]],
 8:[[1130,1235],[1062,1308],[1010,1380]],9:[[820,1690],[600,1720]],10:[[420,1640],[700,1480],[960,1385],[1052,1322],[1140,1238],[1250,1195],[1350,1110]],11:[[1430,900]],12:[[1660,865]],13:[[1860,975]],14:[[2040,1175],[2130,1215]]};
// Where the canoe waits at each stop, in open water beside the sign: across and down, in pixels
const MOOR=[[0,34],[-16,34],[0,34],[-6,34],[-4,-23],[14,-23],[0,-23],[0,-23],[44,-20],[-20,34],[14,-23],[8,34],[18,34],[0,34],[16,34],[-4,34]];
// One paddler, facing right. The paddle swings while the canoe is under way.
const paddler=(x,shirt,hat)=>`<g transform="translate(${x} 0)"><path d="M-6 1C-8-9-5-16 0-17 5-16 6-8 5 1Z" fill="${shirt}"/><circle cx="1" cy="-22" r="4.7" fill="#f3d9b5"/>${hat}
  <g class="stroke"><path d="M6-25 14 8" class="shaft"/><path d="M13 5Q17 7 18 15 14 16 12 12 11 8 13 5Z" fill="#f6c94f"/></g><path d="M0-14 6-23M1-12 10-8" class="arm"/></g>`;
const CANOE=`<ellipse cx="0" cy="12" rx="40" ry="3" class="wet"/>${paddler(-17,'#18233f','<path d="M-6-24H8L5-26Q4-31 0-31T-3-26Z" fill="#f6c94f"/>')}${paddler(13,'#2f6b3f','<path d="M-4-23Q-4-28 1-28T5-24Q1-25-2-22Z" fill="#5b3a1e"/>')}
  <path d="M-41-9Q-44-14-39-14-36-7-29-4-15-1 0-1T29-4Q36-7 39-14 44-14 41-9 37 10 22 11H-22Q-37 10-41-9Z" fill="#b3261e"/><path d="M-37-7Q-20 3 0 3T37-7" class="rim"/>`;

function voyage(box,pages){
  const [W,H]=MAP.size,still=matchMedia('(prefers-reduced-motion:reduce)').matches,$v=s=>box.querySelector(s),LEWIS=LOGOS.length-1;
  const stops=STOPS.map((s,i)=>({i,id:s[0],name:s[1],leg:LEGS[s[2]],text:s[3],at:s[4],year:i?Math.min(1880+i*10,2020):1880,page:pages[s[0]]}));
  // a smooth line through every point: x, y, and which stop it is near
  const pts=[];stops.forEach(s=>{const v=VIA[s.i]||[];pts.push([...s.at,s.i]);v.forEach((p,k)=>pts.push([...p,s.i+(k+1)/(v.length+1)]))});
  const line=[];for(let i=0;i<pts.length-1;i++){const a=pts[Math.max(i-1,0)],b=pts[i],c=pts[i+1],d=pts[Math.min(i+2,pts.length-1)];
    for(let k=0;k<12;k++){const t=k/12,cr=j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t);line.push([cr(0),cr(1),b[2]+(c[2]-b[2])*t])}}
  line.push(pts[pts.length-1]);
  const d=a=>'M'+a.map(p=>p[0].toFixed(0)+' '+p[1].toFixed(0)).join('L'),dry=p=>p[2]>2.17&&p[2]<2.9,portage=line.filter(dry);
  const events=TALES.events.map((e,i)=>({...e,i,f:e.year<2020?(e.year-1880)/10:14+(e.year-2020)/7})).sort((a,b)=>a.f-b.f);
  let on=-1,boat=0,k=1,size=0,raf,timer,year=0,mark=false,touch=false,logo=-1,small=null;

  const here=y=>{const set=new Set(MAP.pieces.filter(p=>p.a<=y&&y<=p.b).map(p=>p.n));return MAP.pieces.filter(p=>set.has(p.n)&&!set.has(p.under))};
  function spots(y){ // the places that can be clicked in a decade, each with the box it fills on the map
    const up=here(y),out=[];
    for(const p of TALES.places){let b=p.box&&y>=p.a&&y<=p.b?p.box:null;
      for(const n of p.on||[]){const q=up.find(x=>x.n===n);if(q)b=b?[Math.min(b[0],q.x),Math.min(b[1],q.y),Math.max(b[2],q.x+q.w),Math.max(b[3],q.y+q.h)]:[q.x,q.y,q.x+q.w,q.y+q.h]}
      if(b)out.push({...p,b})}
    return out.sort((a,b)=>(b.b[2]-b.b[0])*(b.b[3]-b.b[1])-(a.b[2]-a.b[0])*(a.b[3]-a.b[1]))}
  const at=f=>{let i=0;while(i<line.length-2&&line[i+1][2]<=f)i++;const a=line[i],b=line[i+1],t=Math.max(0,Math.min(1,(f-a[2])/((b[2]-a[2])||1)));return[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,i]};

  box.innerHTML=`<div class="vmap"><svg viewBox="0 0 ${W} ${H}" role="group" aria-label="An old map of the camp with a canoe route on it, and a stop for each decade">
    <image href="img/map-base.webp" width="${W}" height="${H}"/><g class="pieces" aria-hidden="true"></g><g class="spots"></g>
    <g aria-hidden="true"><path d="${d(line.filter(p=>p[2]<=2.2))}" class="way"/><path d="${d(line.filter(p=>p[2]>=2.88))}" class="way"/><path d="${d(portage)}" class="port"/><path class="done"/></g>
    <g class="flags"></g>
    ${stops.map(s=>`<a href="#${s.id}" class="stop" data-i="${s.i}" aria-label="${s.name}. ${s.text}"><g class="pin"><circle r="${s.i?20:24}" class="hit"/><circle r="6.5" class="dot"/><g class="sign"><rect x="${s.i?-19.5:-46}" y="-8.5" width="${s.i?39:92}" height="17" rx="2.5" class="tag"/><text y="3.9">${s.name}</text></g></g></a>`).join('')}
    <g class="boat" aria-hidden="true">${CANOE}</g></svg>
    <button type="button" class="vlogo"><svg width="0" height="0" aria-hidden="true"><filter id="ink"><feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 14 -5"/></filter></svg><span><b></b><b></b></span></button><div class="vtip" hidden></div></div>
    <div class="vside"><div class="vnav"><button type="button" data-go="-1">Paddle back</button><button type="button" data-go="1">Paddle on</button></div><div class="vcard" aria-live="polite"></div></div>
    <p class="vfrom">Drawn by John F. Lewis, probably in the 1930s. His map is coloured here, and what came later is added in his style from the camp\u2019s maps of 1962, 1975, 1994 and 2025. Places are approximate, and the little boats are there for company.</p>
    <dialog class="vtale" aria-labelledby="vtitle"></dialog>`;

  function fit(){ // names, flags and canoe keep their size on the screen
    const w=$v('.vmap').clientWidth;if(!w||w===size)return;size=w;k=W/w;small=w<640;box.classList.toggle('small',small);box.style.setProperty('--k',k.toFixed(3));
    box.querySelectorAll('.pin').forEach((p,i)=>p.setAttribute('transform',`translate(${stops[i].at}) scale(${k.toFixed(3)})`));
    // a flag goes at its year on the line, or as near to it as the signs and the other flags allow
    const set=[],far=small?[13,14]:[30,22];
    $v('.flags').innerHTML=events.map(e=>{const n=Math.min(14,Math.floor(e.f));let best=null;
      for(let f=n+.03;f<n+.98;f+=.01){const [x,y]=at(f),gap=Math.abs(f-e.f);if(best&&best.gap<=gap)continue;
        if(stops.some(s=>Math.abs(s.at[0]-x-7*k*(small?.62:1))<(s.i||small?far[0]:57)*k&&Math.abs(s.at[1]-y+8*k*(small?.62:1))<far[1]*k)||set.some(q=>Math.hypot(q.x-x,q.y-y)<(small?9:17)*k||(q.f>f)))continue;best={x,y,f,gap}}
      best??=(([x,y])=>({x,y,f:n+.5}))(at(n+.5));set.push(best);
      return`<g class="flag" role="button" tabindex="0" data-e="${e.i}" aria-label="${esc(e.when+'. '+e.title)}" transform="translate(${best.x.toFixed(0)} ${best.y.toFixed(0)}) scale(${(k*(small?.62:1)).toFixed(3)})"><circle r="13" cy="-6" class="hit"/><path d="M0 2V-19" class="pole"/><path d="M0-19 15-14 0-8Z" class="cloth"/><circle r="3.2" cy="2" class="foot"/></g>`}).join('');
    put(boat);
  }
  function badge(n){ // one logo melts into the next
    if(n===logo)return;const f=$v('.vlogo'),[a,b]=f.querySelectorAll('b'),old=logo;logo=n;
    const pos=(e,i)=>{e.style.visibility=i<0?'hidden':'';e.style.backgroundPosition=`0 ${i/LEWIS*100}%`};
    pos(a,old);pos(b,n);f.setAttribute('aria-label',LOGOS[n]+'. Open it large');
    f.classList.remove('melt');if(old>=0&&!still){void f.offsetWidth;f.classList.add('melt')}}
  function show(y,m){ // put up what stood in that decade; what is new is in red
    if(year===y&&mark===m)return;year=y;mark=m;
    $v('.pieces').innerHTML=here(y).map(p=>{const red=m&&p.a===y&&!p.under&&!p.still;return`<g${red?' class="new"':/^(sail|kayak|fishing)/.test(p.n)?` class="bob" style="animation-delay:-${p.x%5}s"`:''}><svg x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" viewBox="${p.u} ${p.v} ${p.w} ${p.h}"><image href="img/map-pieces${red?'-new':''}.webp" width="${MAP.sheet[0]}" height="${MAP.sheet[1]}"/></svg></g>`}).join('');
    $v('.spots').innerHTML=spots(y).map(p=>`<rect class="spot" data-p="${p.id}" x="${p.b[0]}" y="${p.b[1]}" width="${p.b[2]-p.b[0]}" height="${p.b[3]-p.b[1]}" rx="14"/>`).join('');
  }
  function put(f){ // the canoe, at a place along the line counted in stops
    const [x,y,i]=at(f);
    const n=Math.round(f),near=Math.max(0,1-4*Math.abs(f-n))*k*(small?.62:1),z=k*(small?.46:.74),q=[x+MOOR[n][0]*near,y+MOOR[n][1]*near];
    const ahead=line[Math.min(i+3,line.length-1)][0]-line[Math.max(i-2,0)][0];
    $v('.boat').setAttribute('transform',`translate(${q[0].toFixed(1)} ${q[1].toFixed(1)}) scale(${(ahead<0?-z:z).toFixed(3)} ${z.toFixed(3)})`);
    $v('.done').setAttribute('d',f>0?d(line.slice(0,i+1))+`L${x.toFixed(0)} ${y.toFixed(0)}`:'');
  }
  function go(to){
    cancelAnimationFrame(raf);if(still){boat=to;return put(to)}
    const from=boat,t0=performance.now(),ms=Math.min(2200,700+Math.abs(to-from)*220);box.classList.add('under-way');
    (function step(now){const t=Math.min(1,Math.max(0,(now-t0)/ms)),e=t<.5?4*t*t*t:1-(2-2*t)**3/2;boat=from+(to-from)*e;put(boat);
      if(t<1)raf=requestAnimationFrame(step);else box.classList.remove('under-way')})(t0);
  }
  const place=id=>TALES.places.find(p=>p.id===id);
  const LINK=(id,w)=>`<button type="button" class="link" data-p="${id}">${esc(w)}</button>`;
  const items=(a,b)=>a.map(p=>{const t=TALES.places.find(q=>q.on?.includes(p.n)),w=b(p);return t?LINK(t.id,w):esc(w)}).join('; ').replaceAll('</button>; ',';</button> ');
  function card(){
    const s=stops[on],c=$v('.vcard');c.classList.remove('show');void c.offsetWidth;c.classList.add('show');
    const y=on<0?1930:year,m=on>0&&on<15,im=s?.page?.img,all=spots(y).sort((a,b)=>a.title.localeCompare(b.title));
    const fresh=m?MAP.pieces.filter(p=>p.a===y&&p.say):[],lost=m?MAP.pieces.filter(p=>p.gone&&p.b===y-10):[];
    c.innerHTML=(s?`${im?`<img src="${esc(im.src)}" alt="${esc(im.alt)}">`:''}<div><i>${esc(s.leg)}</i><h3>${esc(s.name)}</h3><p>${esc(s.text)}</p><p><a href="#${s.id}">${on===0?'Read what came before':on===15?'See Kanawana today':'Read about the '+esc(s.name)}</a></p>
      ${fresh.length?`<p class="fresh"><b>New on the map:</b> ${items(fresh,p=>p.say)}.</p>`:''}${lost.length?`<p class="lost"><b>Gone:</b> ${items(lost,p=>p.gone)}.</p>`:''}`
      :`<div><h3>Put in here</h3><p>${touch||small?'Tap Paddle on, or a stop on the route.':'Point to a decade on the route, or use the buttons.'}</p><p>Buildings and places open up when you ${touch||small?'tap':'click'} them. So do the yellow flags, which mark the big days, and the camp\u2019s crest.</p>`)
      +(all.length?`<details><summary>${all.length} places on this map</summary><p>${all.map(p=>LINK(p.id,p.title)).join('; ').replaceAll('</button>; ',';</button> ')}</p></details>`:'')+'</div>';
  }
  function land(i){
    clearTimeout(timer);if(i===on)return;on=i;const y=i===15?2020:stops[i].year;tip();
    box.querySelectorAll('.stop').forEach((b,j)=>b.classList.toggle('on',j===i));
    show(y,i>0&&i<15);badge(i>2?i-3:LEWIS);card();go(i);
    box.querySelector('[data-go="-1"]').disabled=i===0;box.querySelector('[data-go="1"]').disabled=i===15;
  }
  // The light box
  function open(t,big){
    const x=$v('.vtale'),p=t.pic,a=t.article&&pages[t.article];
    const shot=`${p?`<figure><img src="${esc(p.src)}" width="${+p.w}" height="${+p.h}" alt="${esc(t.photo_caption||t.title)}">${t.photo_caption?`<figcaption>${esc(t.photo_caption)}</figcaption>`:''}</figure>`:''}`;
    x.innerHTML=`${big===undefined?'':`<span class="mark" style="background-position:0 ${big/LEWIS*100}%"></span>`}${big===undefined?shot:''}
      <div><p class="when">${esc(t.when||'')}</p><h3 id="vtitle">${esc(t.title)}</h3><p>${esc(t.text)}</p>${t.source?`<p class="src"><b>Source:</b> ${esc(t.source)}${t.url?` <a href="${esc(t.url)}" target="_blank" rel="noopener">See the original</a>`:''}</p>`:''}
      <p class="foot">${a?`<a class="go" href="#${esc(t.article)}${t.heading?'@'+shape(t.heading).replace(/ /g,'-'):''}">${big===undefined?'Read the full story':'Read more'}</a>`:''}<button type="button" data-close>Close</button></p></div>${big===undefined?'':shot}`;
    x.showModal();x.scrollTop=0;
  }
  function tip(e,words){const t=$v('.vtip');if(!words){t.hidden=true;return}
    t.textContent=words;t.hidden=false;const m=$v('.vmap').getBoundingClientRect(),r=e.getBoundingClientRect(),w=t.offsetWidth,up=r.top-m.top-t.offsetHeight-6;
    t.style.left=Math.max(4,Math.min(m.width-w-4,r.left-m.left+r.width/2-w/2))+'px';t.style.top=(up<4?r.bottom-m.top+6:up)+'px'}
  // A finger is wider than a cabin on a small screen: take whatever is nearest to it
  function nearest(e){
    const m=$v('.vmap').getBoundingClientRect(),x=(e.clientX-m.left)*k,y=(e.clientY-m.top)*k,c=[];
    stops.forEach(s=>c.push([Math.hypot(s.at[0]-x,s.at[1]-y)/k-3,()=>on===s.i?location.hash=s.id:land(s.i)]));
    box.querySelectorAll('.flag').forEach(g=>{const [,a,b]=g.getAttribute('transform').match(/translate\((\S+) (\S+)\)/);c.push([Math.hypot(a-x,b-6*k-y)/k-2,()=>open(TALES.events[+g.dataset.e])])});
    spots(year).forEach(p=>{const [a,b,q,r]=p.b,out=Math.hypot(Math.max(a-x,0,x-q),Math.max(b-y,0,y-r))/k;c.push([out+Math.min(9,Math.hypot((a+q)/2-x,(b+r)/2-y)/k*.5),()=>open(p)])});
    c.sort((a,b)=>a[0]-b[0]);if(c[0][0]<16)c[0][1]()}
  box.addEventListener('pointerdown',e=>{touch=e.pointerType!=='mouse'},true);
  box.addEventListener('pointerover',e=>{if(e.pointerType!=='mouse')return;clearTimeout(timer);
    const s=e.target.closest('.stop'),f=e.target.closest('.flag'),p=e.target.closest('.spot');
    if(f){const v=TALES.events[+f.dataset.e];tip(f,`${v.when}: ${v.label}`)}else if(p)tip(p,place(p.dataset.p).title);else tip();
    if(s&&+s.dataset.i!==on)timer=setTimeout(()=>land(+s.dataset.i),220)});
  $v('.vmap').addEventListener('pointerleave',()=>{clearTimeout(timer);tip()});
  box.addEventListener('focusin',e=>{const a=e.target.closest('.stop');if(a&&!touch&&a.matches(':focus-visible'))land(+a.dataset.i)});
  box.addEventListener('click',e=>{const t=e.target,b=t.closest('[data-go]'),x=$v('.vtale');
    if(t===x||t.closest('[data-close]'))return x.close();
    if(t.closest('.vtale a[href^="#"]'))return x.close();
    if(b)return land(on<0?(b.dataset.go>0?0:15):Math.min(15,Math.max(0,on+ +b.dataset.go)));
    if(t.closest('.vlogo'))return open(TALES.logos[logo],logo);
    if(touch&&t.closest('.vmap')){e.preventDefault();return nearest(e)}
    const f=t.closest('.flag'),p=t.closest('[data-p]');
    if(f)open(TALES.events[+f.dataset.e]);else if(p)open(place(p.dataset.p))});
  box.addEventListener('keydown',e=>{const f=e.target.closest('.flag');if(f&&(e.key==='Enter'||e.key===' ')){e.preventDefault();open(TALES.events[+f.dataset.e])}});
  show(1930,false);badge(LEWIS);fit();card();box.querySelector('[data-go="-1"]').disabled=true;new ResizeObserver(fit).observe($v('.vmap'));
}
