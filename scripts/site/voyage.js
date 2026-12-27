// The map on the home page: the history of the camp, paddled one decade at a time across John F. Lewis's old map.
// scripts/site/map/draw.py makes the pictures and MAP, the list of what stood where and when. build.py puts it all into index.html.
const LEGS=['Lake Saint-Joseph','A lake of its own','War and after','Everything changes','Towards a hundred','The green camp'];
// id, name on the map, leg, what happened; then where the stop is, and the part of the map to look at: middle x, middle y, width. Last, the side for the card.
const STOPS=[
['before-1894','Pre-Kanawana',0,'The put-in. The Montreal YMCA has no camp yet, only boys, a city summer and an idea.',[2640,150],[2800,380,1050],'l'],
['kanawana-in-the-1890s','1890s',0,'In 1894 a party of 23 goes camping at Lake Saint-Joseph. Four years later the YMCA buys two of the islands.',[2965,165],[2780,400,1050],'l'],
['kanawana-in-the-1900s','1900s',0,'Tents, a club house, a wharf, and a bridge called the Suez.',[3060,382],[2800,400,1050],'l'],
['kanawana-in-the-1910s','1910s',1,'Everything is carried to a new lake at Saint-Sauveur, and the lake is given a name: Kanawana.',[2655,1660],[2380,1250,1500],'l'],
['kanawana-in-the-1920s','1920s',1,'A new dining hall, a Council Ring, and an election won with pillows.',[2420,1755],[2230,1300,1750],'l'],
['kanawana-in-the-1930s','1930s',1,'Lean years, carved torches, a camp newspaper, and eleven days of rain.',[2150,1500],[2020,1070,1500],'l'],
['kanawana-in-the-1940s','1940s',2,'The Chief goes to war. Evacuated boys come to camp, and the youngest go on strike.',[1790,1170],[1950,960,1500],'l'],
['kanawana-in-the-1950s','1950s',2,'The Long House opens on the waterfront, and the Voyageurs set out.',[1470,1270],[1850,1200,1800],'w'],
['kanawana-in-the-1960s','1960s',3,'Seven boys paddle to Ottawa for the country\u2019s birthday. A year later, girls come to camp.',[1190,1190],[1980,1130,2050],'w'],
['kanawana-in-the-1970s','1970s',3,'The first all-female canoe trip, water pistols full of paint, and Stuart McLean on staff.',[960,1470],[1700,1250,2300],'w'],
['kanawana-in-the-1980s','1980s',4,'Two brothers take their turns as director, 6,500 posters go out in the mail, and there is acid rain.',[385,1690],[1250,1300,2500],'w r'],
['kanawana-in-the-1990s','1990s',4,'The camp turns a hundred, and then splits its top job in two.',[1375,985],[1900,1080,1700],'w'],
['kanawana-in-the-2000s','2000s',5,'The green shift begins, and the first Pip Award goes to the man who wrote the camp song.',[1540,860],[2000,1060,1500],'w'],
['kanawana-in-the-2010s','2010s',5,'Twelve new cabins, and a 120th birthday.',[1760,905],[2300,1100,1500],'l'],
['kanawana-in-the-2020s','2020s',5,'Two silent summers, and then the gates open again.',[1950,1085],[2400,1180,1700],'l'],
['kanawana-today','Now',5,'The take-out. Pull up the canoe and see what a summer is like today.',[2222,1190],[2300,1150,1500],'l']];
// The way between the stops: extra points after each stop, by its number
const VIA={0:[[2800,130]],1:[[3070,200],[3110,290]],2:[[3040,560],[3010,760],[2985,1150],[2900,1560],[2760,1655]],3:[[2560,1790]],4:[[2290,1640]],5:[[2030,1390],[1900,1235]],6:[[1690,1170],[1580,1200]],7:[[1330,1240]],
 8:[[1130,1235],[1062,1308],[1010,1380]],9:[[820,1690],[600,1720]],10:[[420,1640],[700,1480],[960,1385],[1052,1322],[1140,1238],[1250,1195],[1350,1110]],11:[[1430,900]],12:[[1660,865]],13:[[1860,975]],14:[[2040,1175],[2130,1215]]};

function voyage(box,pages){
  const [W,H]=MAP.size,still=matchMedia('(prefers-reduced-motion:reduce)').matches,$v=s=>box.querySelector(s);
  const stops=STOPS.map((s,i)=>({i,id:s[0],name:s[1],leg:LEGS[s[2]],text:s[3],at:s[4],cam:s[5],side:s[6],year:i?Math.min(1880+i*10,2020):1880,page:pages[s[0]]}));
  // a smooth line through every point: x, y, and which stop it is near
  const pts=[];stops.forEach(s=>{const v=VIA[s.i]||[];pts.push([...s.at,s.i]);v.forEach((p,k)=>pts.push([...p,s.i+(k+1)/(v.length+1)]))});
  const line=[];for(let i=0;i<pts.length-1;i++){const a=pts[Math.max(i-1,0)],b=pts[i],c=pts[i+1],d=pts[Math.min(i+2,pts.length-1)];
    for(let k=0;k<12;k++){const t=k/12,cr=j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t);line.push([cr(0),cr(1),b[2]+(c[2]-b[2])*t])}}
  line.push(pts[pts.length-1]);
  const d=a=>'M'+a.map(p=>p[0].toFixed(0)+' '+p[1].toFixed(0)).join('L'),dry=p=>p[2]>2.17&&p[2]<2.9,portage=line.filter(dry);
  let on=-1,boat=0,cam=null,raf,timer,settled=0,tall=null,year=0,touch=false,lift=0,logo=-1;

  const here=y=>{const set=new Set(MAP.pieces.filter(p=>p.a<=y&&y<=p.b).map(p=>p.n));return MAP.pieces.filter(p=>set.has(p.n)&&!set.has(p.under))};
  const whole=()=>tall?[1000,0,H*.86,H]:[0,0,W,H];
  function view(s){ // the part of the map to show at a stop, never past the edge
    let [x,y,w]=s.cam;const r=tall?.86:W/H;if(tall){w=Math.max(900,w*.72);x+=(s.at[0]-x)*.25;y+=(s.at[1]-y)*.25}
    const h=w/r;return[Math.min(Math.max(0,x-w/2),W-w),Math.min(Math.max(0,y-h/2),H-h),w,h]}
  function draw(){
    const t=box.clientWidth<700;if(t===tall)return;tall=t;on=-1;year=0;
    box.innerHTML=`<div class="vmap${t?' tall':''}"><svg role="group" aria-label="An old map of the camp with a canoe route on it, and a stop for each decade">
      <image href="img/map-base.webp" width="${W}" height="${H}"/><g class="pieces" aria-hidden="true"></g>
      <g aria-hidden="true"><path d="${d(line.filter(p=>p[2]<=2.2))}" class="way"/><path d="${d(line.filter(p=>p[2]>=2.88))}" class="way"/><path d="${d(portage)}" class="port"/><path class="done"/></g>
      <g class="boat" aria-hidden="true"><path d="M-21-3Q-19 7-10 7H10Q19 7 21-3Q12 2 0 2T-21-3Z"/><path d="M-7 2-9-7M8 2 6-7M-13-6 1 10" class="crew"/></g>
      ${stops.map(s=>`<a href="#${s.id}" class="stop" data-i="${s.i}" aria-label="${s.name}. ${s.text}"><g class="pin"><circle r="26" class="hit"/><rect x="${s.i?-27:-62}" y="-13" width="${s.i?54:124}" height="26" rx="3" class="tag"/><text y="6">${s.name}</text></g></a>`).join('')}
      </svg><div class="vyear" aria-hidden="true"></div>
      <figure class="vlogo"><svg width="0" height="0" aria-hidden="true"><filter id="ink"><feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 14 -5"/></filter></svg><div role="img"><b></b><b></b></div><figcaption></figcaption></figure>${t?'':'<div class="vcard" hidden></div>'}</div>
      <div class="vnav"><button type="button" data-go="-1">Paddle back</button><p>${t?'Or tap a stop.':'Point to a stop to land there. Click to read it.'}</p><button type="button" data-go="1">Paddle on</button></div>
      ${t?'<div class="vcard" hidden></div>':''}
      <p class="vfrom">Drawn by John F. Lewis, probably in the 1930s. His map is coloured here, and what came later is added in his style from the camp\u2019s maps of 1962, 1975, 1994 and 2025. Places are approximate. The names and crests are the ones printed or worn at the time.</p>`;
    lift=0;logo=-1;look(whole());boat=0;put(0);show(1930,false);badge(LOGOS.length-1);
  }
  function look(v){cam=v;$v('svg').setAttribute('viewBox',v.map(n=>n.toFixed(1)).join(' '));
    // names and canoe keep their size on the screen
    const k=v[2]/$v('.vmap').clientWidth||1;
    box.querySelectorAll('.pin').forEach((p,i)=>p.setAttribute('transform',`translate(${stops[i].at}) scale(${(k*(tall?(on<0?.7:.9):1)).toFixed(3)})`));
    box.style.setProperty('--k',k.toFixed(3));put(boat);
    // the logo: at rest it is the title of the map, under way it rides in a corner of the screen
    const f=$v('.vlogo'),w=$v('.vmap').clientWidth,to=tall?{w:112,y:10}:{w:Math.max(150,w*.185),y:18},left=on>=0&&on<3,x1=left?(tall?10:22):w-to.w-(tall?10:20),y1=left?(tall?$v('.vmap').clientHeight-144:92):to.y,mix=(a,b)=>a+(b-a)*lift;
    f.style.width=mix(545/k,to.w)+'px';f.style.transform=`translate(${mix((1393-272-v[0])/k,x1).toFixed(1)}px,${mix((1972-195-v[1])/k,y1).toFixed(1)}px)`;f.style.setProperty('--up',lift.toFixed(3))}
  function badge(n){ // one logo melts into the next
    if(n===logo)return;const f=$v('.vlogo'),[a,b]=f.querySelectorAll('b'),old=logo;logo=n;
    const at=(e,i)=>{e.style.visibility=i<0?'hidden':'';e.style.backgroundPosition=`0 ${i/(LOGOS.length-1)*100}%`};
    at(a,old);at(b,n);f.querySelector('div').setAttribute('aria-label',LOGOS[n]);f.querySelector('figcaption').textContent=LOGOS[n];
    f.classList.remove('melt');if(old>=0&&!still){void f.offsetWidth;f.classList.add('melt')}}
  function show(y,mark){ // put up what stood in that decade; what is new is in red
    if(year===y+(mark?.5:0))return;year=y+(mark?.5:0);const g=$v('.pieces');
    g.innerHTML=here(y).map(p=>`<svg x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" viewBox="${p.u} ${p.v} ${p.w} ${p.h}"${mark&&p.a===y&&!p.under?' class="new"':''}><image href="img/map-pieces${mark&&p.a===y&&!p.under?'-new':''}.webp" width="${MAP.sheet[0]}" height="${MAP.sheet[1]}"/></svg>`).join('');
  }
  function put(f){ // the canoe, at a place along the line counted in stops
    let i=0;while(i<line.length-2&&line[i+1][2]<=f)i++;const a=line[i],b=line[i+1],t=Math.min(1,(f-a[2])/((b[2]-a[2])||1)),x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t,k=cam[2]/$v('.vmap').clientWidth||1;
    // it rides just ahead of the stop, so that the sign does not hide it
    let j=i,left=(tall?44:52)*k,q=[x,y];while(left>0&&j<line.length-1){j++;const s=Math.hypot(line[j][0]-q[0],line[j][1]-q[1]);if(s>left)q=[q[0]+(line[j][0]-q[0])*left/s,q[1]+(line[j][1]-q[1])*left/s];else q=line[j];left-=s}
    if(left>0)q=[q[0]+left,q[1]];
    $v('.boat').setAttribute('transform',`translate(${q[0].toFixed(1)} ${q[1].toFixed(1)}) scale(${(q[0]<x?-k:k).toFixed(3)} ${k.toFixed(3)})`);
    $v('.done').setAttribute('d',f>0?d(line.slice(0,i+1))+`L${x.toFixed(0)} ${y.toFixed(0)}`:'');
  }
  function go(to,v,then){
    cancelAnimationFrame(raf);const l0=lift,l1=on>=0?1:0;if(still){boat=to;lift=l1;look(v);return then&&then()}
    const from=boat,c=cam,t0=performance.now(),ms=Math.min(1700,700+Math.abs(to-from)*130);settled=t0+ms;
    (function step(now){const t=Math.min(1,Math.max(0,(now-t0)/ms)),e=t<.5?4*t*t*t:1-(2-2*t)**3/2;boat=from+(to-from)*e;lift=l0+(l1-l0)*e;look(c.map((n,i)=>n+(v[i]-n)*e));
      if(t<1)raf=requestAnimationFrame(step);else then&&then()})(t0);
  }
  function land(i){
    clearTimeout(timer);if(i===on)return;on=i;const s=stops[i],a=s.page,im=a?.img,y=i===15?2020:s.year,mark=i>0&&i<15;
    box.querySelectorAll('.stop').forEach((b,j)=>b.classList.toggle('on',j===i));
    const fresh=mark?MAP.pieces.filter(p=>p.a===y&&p.say).map(p=>p.say):[],lost=mark?MAP.pieces.filter(p=>p.gone&&p.b===y-10).map(p=>p.gone):[];
    const card=$v('.vcard'),yr=$v('.vyear');card.hidden=true;$v('.vmap').classList.add('in');
    const swap=()=>{show(y,mark);badge(i);yr.textContent=s.name;yr.classList.add('up')};
    if(still)swap();else setTimeout(()=>on===i&&swap(),380);
    card.innerHTML=`${im?`<img src="${esc(im.src)}" alt="${esc(im.alt)}">`:''}<div><i>${esc(s.leg)}</i><h3>${esc(s.name)}</h3><p>${esc(s.text)}</p>${fresh.length?`<p class="fresh"><b>New on the map:</b> ${esc(list(fresh))}.</p>`:''}${lost.length?`<p class="lost"><b>Gone:</b> ${esc(list(lost))}.</p>`:''}<a href="#${s.id}">${i===0?'Read what came before':i===15?'See Kanawana today':'Read about the '+esc(s.name)}</a></div>`;
    card.className='vcard '+s.side;card.hidden=false;void card.offsetWidth;card.classList.add('show');
    go(i,view(s));
    box.querySelector('[data-go="-1"]').disabled=i===0;box.querySelector('[data-go="1"]').disabled=i===15;
  }
  const list=a=>a.map((s,i)=>i?s.replace(/^(The|A|An|Cabins|Five|Six|Washrooms|Twelve) /,m=>m.toLowerCase()):s).join('; ');
  function away(){clearTimeout(timer);on=-1;$v('.vcard').hidden=true;$v('.vmap').classList.remove('in');$v('.vyear').classList.remove('up');box.querySelectorAll('.stop.on').forEach(a=>a.classList.remove('on'));box.querySelectorAll('.vnav button').forEach(b=>b.disabled=false);badge(LOGOS.length-1);go(boat,whole())}
  box.addEventListener('pointerdown',e=>{touch=e.pointerType!=='mouse'},true);
  // Stops slide under the pointer while the map is moving, so wait until it has settled
  box.addEventListener('pointermove',e=>{if(e.pointerType!=='mouse')return;const a=e.target.closest('.stop'),c=e.target.closest('.vcard'),wait=settled-performance.now();
    clearTimeout(timer);
    if(a&&+a.dataset.i!==on){if(wait>0)return;const i=+a.dataset.i;timer=setTimeout(()=>land(i),160)}
    else if(!a&&!c&&on>=0&&e.target.closest('.vmap'))timer=setTimeout(away,Math.max(1600,wait))});
  box.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&on>=0){clearTimeout(timer);timer=setTimeout(away,900)}});
  box.addEventListener('pointerover',e=>{if(e.target.closest('.vnav'))clearTimeout(timer)});
  box.addEventListener('focusin',e=>{const a=e.target.closest('.stop');if(a&&!touch&&a.matches(':focus-visible'))land(+a.dataset.i)});
  box.addEventListener('click',e=>{const a=e.target.closest('.stop'),b=e.target.closest('[data-go]');
    if(a&&touch&&+a.dataset.i!==on){e.preventDefault();land(+a.dataset.i)}
    else if(b)land(on<0?(b.dataset.go>0?Math.min(15,Math.round(boat)+(boat?1:0)):Math.max(0,Math.round(boat)-1)):Math.min(15,Math.max(0,on+ +b.dataset.go)));
    else if(!a&&touch&&on>=0&&e.target.closest('.vmap'))away()});
  box.addEventListener('keydown',e=>{if(e.key==='Escape'&&on>=0)away()});
  draw();new ResizeObserver(()=>{draw();if(cam)look(on>=0?view(stops[on]):whole())}).observe(box);
}
