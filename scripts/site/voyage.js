// The map on the home page: the history of the camp drawn as a canoe route, one stop per decade.
// build.py puts this file and voyage.css into index.html. The ground is made up, and the map says so.
const LEGS=['Lake Saint-Joseph','A lake of its own','War and after','Everything changes','Towards a hundred','The green camp'];
// id, name on the map, leg, what happened, what the map shows there
const STOPS=[
['before-1894','Pre-Kanawana',0,'The put-in. The Montreal YMCA has no camp yet, only boys, a city summer and an idea.'],
['kanawana-in-the-1890s','1890s',0,'In 1894 a party of 23 goes camping at Lake Saint-Joseph. Four years later the YMCA buys two of the islands.'],
['kanawana-in-the-1900s','1900s',0,'Tents, a club house, a wharf, and a bridge called the Suez.'],
['kanawana-in-the-1910s','1910s',1,'Everything is carried to a new lake at Saint-Sauveur, and the lake is given a name: Kanawana.'],
['kanawana-in-the-1920s','1920s',1,'A new dining hall, a Council Ring, and an election won with pillows.'],
['kanawana-in-the-1930s','1930s',1,'Lean years, carved torches, a camp newspaper, and eleven days of rain.'],
['kanawana-in-the-1940s','1940s',2,'The Chief goes to war. Evacuated boys come to camp, and the youngest go on strike.'],
['kanawana-in-the-1950s','1950s',2,'The Long House opens on the waterfront, and the Voyageurs set out.'],
['kanawana-in-the-1960s','1960s',3,'Seven boys paddle to Ottawa for the country\u2019s birthday. A year later, girls come to camp.'],
['kanawana-in-the-1970s','1970s',3,'The first all-female canoe trip, water pistols full of paint, and Stuart McLean on staff.'],
['kanawana-in-the-1980s','1980s',4,'Two brothers take their turns as director, 6,500 posters go out in the mail, and there is acid rain.'],
['kanawana-in-the-1990s','1990s',4,'The camp turns a hundred, and then splits its top job in two.'],
['kanawana-in-the-2000s','2000s',5,'The green shift begins, and the first Pip Award goes to the man who wrote the camp song.'],
['kanawana-in-the-2010s','2010s',5,'Twelve new cabins, and a 120th birthday.'],
['kanawana-in-the-2020s','2020s',5,'Two silent summers, and then the gates open again.'],
['kanawana-today','Now',5,'The take-out. Pull up the canoe and see what a summer is like today.']];
// x, y, half the width of the water there, and where the name goes. The first set is for wide screens.
const COURSE={wide:{w:1200,h:760,at:[
[104,150,16,'b'],[205,118,40,'t'],[345,176,44,'b'],[545,110,20,'t'],[690,168,58,'b'],[850,112,46,'t'],[1035,178,16,'t'],[1105,330,34,'l'],[930,392,30,'b'],[770,322,40,'t'],[600,396,34,'b'],[435,322,22,'t'],[262,392,46,'b'],[92,470,24,'r'],[188,610,16,'t'],[372,648,52,'b']]},
tall:{w:400,h:1240,at:[
[86,66,16,'t'],[190,122,26,'t'],[318,170,28,'b'],[205,268,14,'b'],[82,340,36,'b'],[214,400,28,'t'],[332,470,12,'b'],[250,560,22,'l'],[92,590,20,'b'],[96,712,26,'b'],[236,690,24,'t'],[330,780,16,'b'],[232,872,28,'l'],[88,900,16,'t'],[116,1010,12,'r'],[262,1066,34,'t']]}};
const TINT=[[0,'#a9cfd6'],[14,'#dfe3b4'],[34,'#d3dca6'],[56,'#c6d398'],[80,'#d6d69c'],[106,'#e2d6a2'],[134,'#e6cd98'],[164,'#dfbf88'],[1e9,'#d5ae78']];

function hash(x,y){let n=(x*374761393+y*668265263)|0;n=Math.imul(n^(n>>>13),1274126177);return((n^(n>>>16))>>>0)/4294967295}
function noise(x,y){const i=Math.floor(x),j=Math.floor(y),f=t=>t*t*(3-2*t),u=f(x-i),v=f(y-j);
  return (hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v}
// A smooth line through the stops: x, y, half width, and which stop it is near
function course(at){
  const out=[],n=24;
  for(let i=0;i<at.length-1;i++){const a=at[Math.max(i-1,0)],b=at[i],c=at[i+1],d=at[Math.min(i+2,at.length-1)];
    for(let k=0;k<n;k++){const t=k/n,cr=j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t);
      const pinch=1-.55*Math.sin(Math.PI*t);
      // the portage from Lake Saint-Joseph to Kanawana is dry land
      const dry=i===2&&t>.3&&t<.68;
      out.push([cr(0),cr(1),dry?-26:Math.max(17,(b[2]*(1-t)+c[2]*t)*pinch),i+t])}}
  const e=at[at.length-1];out.push([e[0],e[1],e[2],at.length-1]);return out;
}
// Height above the water at every corner of a grid, then one closed shape per contour (marching squares)
function ground(w,h,line,g=8){
  const E=6,X=Math.ceil(w/g)+2*E+1,Y=Math.ceil(h/g)+2*E+1,H=new Float32Array(X*Y);
  for(let y=0;y<Y;y++)for(let x=0;x<X;x++){
    if(!x||!y||x===X-1||y===Y-1){H[y*X+x]=1e6;continue}
    const px=(x-E)*g,py=(y-E)*g;let d=1e9;
    for(const p of line){const q=Math.hypot(px-p[0],py-p[1])-p[2];if(q<d)d=q}
    const far=Math.min(1,Math.max(0,d+4)/50);
    H[y*X+x]=d*.72+(noise(px/26,py/26)-.5)*15+far*((noise(px/95+9,py/95+4)-.36)*128+(noise(px/40+3,py/40)-.5)*34);
  }
  return L=>{
    const next=new Map(),pt=new Map(),v=(x,y)=>H[y*X+x]-L;
    const edge=(x,y,s)=>{ // s 0: top edge of the cell, 1: left edge
      const k=(y*X+x)*2+s;
      if(!pt.has(k)){const a=v(x,y),b=s?v(x,y+1):v(x+1,y),t=Math.min(.96,Math.max(.04,a/(a-b)));pt.set(k,s?[(x-E)*g,(y-E+t)*g]:[(x-E+t)*g,(y-E)*g])}
      return k};
    for(let y=0;y<Y-1;y++)for(let x=0;x<X-1;x++){
      const c=(v(x,y)<0)|(v(x+1,y)<0)<<1|(v(x+1,y+1)<0)<<2|(v(x,y+1)<0)<<3;if(!c||c===15)continue;
      const T=()=>edge(x,y,0),R=()=>edge(x+1,y,1),B=()=>edge(x,y+1,0),W=()=>edge(x,y,1),go=(a,b)=>next.set(a,b);
      // low ground stays on the same side of every step, so the steps join up into rings
      ({1:()=>go(W(),T()),2:()=>go(T(),R()),4:()=>go(R(),B()),8:()=>go(B(),W()),3:()=>go(W(),R()),6:()=>go(T(),B()),12:()=>go(R(),W()),9:()=>go(B(),T()),
        5:()=>{go(W(),T());go(R(),B())},10:()=>{go(T(),R());go(B(),W())},7:()=>go(W(),B()),14:()=>go(T(),W()),13:()=>go(R(),T()),11:()=>go(B(),R())})[c]();
    }
    let out='';const f=n=>n.toFixed(1);
    while(next.size){const s=next.keys().next().value,ring=[];let k=s;
      while(next.has(k)){ring.push(pt.get(k));const n=next.get(k);next.delete(k);k=n}
      if(ring.length<5)continue;
      const m=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2],z=m(ring[ring.length-1],ring[0]);out+=`M${f(z[0])} ${f(z[1])}`;
      ring.forEach((p,i)=>{const q=m(p,ring[(i+1)%ring.length]);out+=`Q${f(p[0])} ${f(p[1])} ${f(q[0])} ${f(q[1])}`});out+='Z';
    }
    return out;
  };
}
const ICON={tent:'<path d="M-9 7 0-8 9 7ZM0-8-3 7M0-8 4 7"/>',star:'<path d="M0-9 2.6-3 9-2.6 4 1.6 5.6 8 0 4.4-5.6 8-4 1.6-9-2.6-2.6-3Z"/>',flag:'<path d="M-5 9V-9L8-4-5 1"/>'};

function voyage(box,pages,arms){
  let kind='',on=-1,at,line,zoom,timer,moving=0,boat=0,raf;
  const still=matchMedia('(prefers-reduced-motion:reduce)').matches,$v=s=>box.querySelector(s),stops=STOPS.map((s,i)=>({i,id:s[0],name:s[1],leg:LEGS[s[2]],text:s[3],page:pages[s[0]]}));
  function draw(){
    const k=box.clientWidth<700?'tall':'wide';if(k===kind)return;kind=k;on=-1;
    const c=COURSE[k],{w,h}=c;at=c.at;line=course(at);const g=ground(w,h,line),d=a=>'M'+a.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L');
    const port=line.filter(p=>p[3]>=2.24&&p[3]<=2.74),mid=port[port.length>>1],water=TINT[0][1],step=k==='wide'?100:80,grid=[];
    for(let x=step;x<w;x+=step)grid.push(`M${x} 0V${h}`);for(let y=step;y<h;y+=step)grid.push(`M0 ${y}H${w}`);
    const land=TINT.slice(1).reverse().map(([L,t])=>`<path d="${L>1e6?`M-60-60H${w+60}V${h+60}H-60Z`:g(L)}" fill="${t}" class="${L===80||L===164?'index':'line'}"/>`).join('');
    const rapid=j=>{const p=line.filter(q=>q[3]>j+.35&&q[3]<j+.68&&Math.round(q[3]*24)%3===0);return p.map((q,i)=>{const r=line[Math.min(line.indexOf(q)+1,line.length-1)],a=Math.atan2(r[1]-q[1],r[0]-q[0])*180/Math.PI;return`<path d="M-2-7 2 0-2 7" transform="translate(${q[0].toFixed(1)} ${q[1].toFixed(1)}) rotate(${a.toFixed(0)})"/>`}).join('')};
    box.innerHTML=`<div class="vmap" style="aspect-ratio:${w}/${h}"><svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid slice" role="group" aria-label="A map of the camp's history as a canoe route, with a stop for each decade"><g class="vzoom">
      <g aria-hidden="true">${land}<path d="${g(0)}" fill="${water}" class="shore"/><path d="${g(-14)}" class="deep"/><path d="${g(-30)}" class="deep"/>
      <path d="${grid.join('')}" class="grid"/>
      <g class="rapids">${rapid(5)}${rapid(13)}</g>
      <path d="${d(line)}" class="way"/><path d="${d(port)}" class="port"/>
      <g class="sign" transform="translate(${mid[0].toFixed(0)} ${(mid[1]+(k==='wide'?-22:-20)).toFixed(0)})"><rect x="-10" y="-10" width="20" height="20" rx="3"/><text y="5.5">P</text></g>
      <path d="" class="done"/></g>
      <g class="boat" aria-hidden="true"><path d="M-21-3Q-19 7-10 7H10Q19 7 21-3Q12 2 0 2T-21-3Z"/><path d="M-7 2-9-7M8 2 6-7M-13-6 1 10" class="crew"/></g>
      ${stops.map(s=>{const p=at[s.i],o={t:[0,-24,'middle'],b:[0,38,'middle'],l:[-22,6,'end'],r:[22,6,'start']}[p[3]];
        return`<a href="#${s.id}" class="stop" data-i="${s.i}" aria-label="${s.name}. ${s.text}"><circle cx="${p[0]}" cy="${p[1]}" r="30" class="hit"/><g transform="translate(${p[0]} ${p[1]})"><circle r="14" class="ring"/><g class="icon">${ICON[s.i===0?'star':s.i===15?'flag':'tent']}</g><text x="${o[0]}" y="${o[1]}" text-anchor="${o[2]}">${s.name}</text></g></a>`}).join('')}
      </g></svg>
      <div class="vcard" hidden></div>
      <div class="vlegend">${arms||''}<div><b>Kanawana, 1894 to now</b><span>Scale: one stop to ten years</span><span><svg viewBox="0 0 26 10"><path d="M0 5H26" class="way"/></svg>Canoe route</span><span><svg viewBox="0 0 26 10"><path d="M0 5H26" class="port"/></svg>Portage</span><span>Not to be used for navigation</span></div></div></div>
      <div class="vnav"><button type="button" data-go="-1">Paddle back</button><p>${k==='wide'?'Point to a stop to land there. Click to read it.':'Tap a stop to land there.'}</p><button type="button" data-go="1">Paddle on</button></div>`;
    zoom=$v('.vzoom');put(0);boat=0;
  }
  function put(f){ // the canoe, at a place along the line counted in stops
    const n=Math.min(line.length-1,Math.max(0,f*24)),i=Math.floor(n),a=line[i],b=line[Math.min(i+1,line.length-1)],t=n-i,x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t;
    // the canoe rides just ahead of the stop, so that the marker does not hide it
    let j=i,left=38,q=[x,y];while(left>0&&j<line.length-1){j++;const s=Math.hypot(line[j][0]-q[0],line[j][1]-q[1]);if(s>left)q=[q[0]+(line[j][0]-q[0])*left/s,q[1]+(line[j][1]-q[1])*left/s];else q=line[j];left-=s}
    if(left>0)q=[q[0]+left,q[1]];
    $v('.boat').setAttribute('transform',`translate(${q[0].toFixed(1)} ${(q[1]+2).toFixed(1)}) scale(${q[0]<x?-1:1} 1)`);
    $v('.done').setAttribute('d',i?'M'+line.slice(0,i+1).map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L')+`L${x.toFixed(1)} ${y.toFixed(1)}`:'');
  }
  function paddle(to){
    cancelAnimationFrame(raf);if(still){boat=to;return put(to)}
    const from=boat,t0=performance.now(),ms=Math.min(1600,450+Math.abs(to-from)*160);
    (function go(now){const t=Math.min(1,Math.max(0,(now-t0)/ms)),e=t<.5?2*t*t:1-((2-2*t)**2)/2;boat=from+(to-from)*e;put(boat);if(t<1)raf=requestAnimationFrame(go)})(t0);
  }
  function land(i,after){
    clearTimeout(timer);if(i===on)return;on=i;const s=stops[i],p=at[i],{w,h}=COURSE[kind],z=kind==='wide'?1.75:1.5;
    moving=performance.now()+(still?0:520);
    zoom.style.transform=`translate(${p[0]*(1-z)}px,${p[1]*(1-z)}px) scale(${z})`;
    box.querySelectorAll('.stop').forEach((a,j)=>a.classList.toggle('on',j===i));$v('.vmap').classList.add('in');paddle(i);
    const card=$v('.vcard'),a=s.page,im=a?.img;
    card.innerHTML=`${im?`<img src="${esc(im.src)}" alt="${esc(im.alt)}">`:''}<div><i>${esc(s.leg)}</i><h3>${esc(s.name)}</h3><p>${esc(s.text)}</p><a href="#${s.id}">${i===0?'Read what came before':i===15?'See Kanawana today':'Read about the '+esc(s.name)}</a></div>`;
    card.hidden=false;
    if(kind==='wide'){const right=p[0]<w/2;card.style.cssText=(right?`left:${(p[0]+62)/w*100}%`:`right:${(w-p[0]+62)/w*100}%`)+`;top:${Math.min(Math.max(p[1]/h*100,30),66)}%`}
    else card.style.cssText=p[1]/h<.5?`top:${(p[1]+70)/h*100}%`:`bottom:${(h-p[1]+70)/h*100}%`;
    card.classList.remove('show');void card.offsetWidth;card.classList.add('show');
    box.querySelector('[data-go="-1"]').disabled=i===0;box.querySelector('[data-go="1"]').disabled=i===15;
  }
  function away(){clearTimeout(timer);on=-1;zoom.style.transform='';$v('.vcard').hidden=true;$v('.vmap').classList.remove('in');box.querySelectorAll('.stop.on').forEach(a=>a.classList.remove('on'));box.querySelectorAll('.vnav button').forEach(b=>b.disabled=false);moving=performance.now()+(still?0:520)}
  let touch=false;
  box.addEventListener('pointerdown',e=>{touch=e.pointerType!=='mouse'},true);
  // Stops slide under the pointer while the map is moving, so wait until it has settled
  box.addEventListener('pointermove',e=>{if(e.pointerType!=='mouse')return;const a=e.target.closest('.stop'),c=e.target.closest('.vcard');
    clearTimeout(timer);
    if(a&&+a.dataset.i!==on){const i=+a.dataset.i;timer=setTimeout(()=>land(i),Math.max(110,moving-performance.now()))}
    else if(!a&&!c&&on>=0&&e.target.closest('.vmap'))timer=setTimeout(away,Math.max(650,moving-performance.now()))});
  box.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&on>=0){clearTimeout(timer);timer=setTimeout(away,500)}});
  box.addEventListener('focusin',e=>{const a=e.target.closest('.stop');if(a&&!touch&&a.matches(':focus-visible'))land(+a.dataset.i)});
  box.addEventListener('click',e=>{const a=e.target.closest('.stop'),b=e.target.closest('[data-go]');
    if(a&&touch&&+a.dataset.i!==on){e.preventDefault();land(+a.dataset.i)}
    else if(b)land(on<0?(b.dataset.go>0?Math.min(15,Math.round(boat)+(boat?1:0)):Math.max(0,Math.round(boat)-1)):Math.min(15,Math.max(0,on+ +b.dataset.go)));
    else if(!a&&touch&&on>=0&&!e.target.closest('.vcard'))away()});
  box.addEventListener('keydown',e=>{if(e.key==='Escape'&&on>=0)away()});
  draw();new ResizeObserver(draw).observe(box);
}
