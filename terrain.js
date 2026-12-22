'use strict';
(()=>{
const S=window.BF_SPATIAL,E=id=>document.getElementById(id),canvas=E('terrainCanvas'),ctx=canvas.getContext('2d'),status=E('terrainStatus');
const b=S.bbox, z=11,N=2**z, centerLat=(b[1]+b[3])/2,centerLon=(b[0]+b[2])/2;
const tx=lon=>(lon+180)/360*N,ty=lat=>(1-Math.asinh(Math.tan(lat*Math.PI/180))/Math.PI)/2*N;
const xmin=tx(b[0]),xmax=tx(b[2]),ymin=ty(b[3]),ymax=ty(b[1]);
const tileSet=new Map(), A=54, years=[...new Set(S.mapped.flatMap(x=>Object.keys(x.counts)))].sort();
E('terrainYear').innerHTML='<option value="">All marked editions</option>'+years.map(y=>'<option>'+y+'</option>').join('');
let mesh=null,min=0,max=0,bearing=.45,pitch=.92,zoom=1,ex=3,drag=null,w=0,h=0;
function loadTile(x,y){return new Promise((resolve,reject)=>{const img=new Image();img.crossOrigin='anonymous';img.onload=()=>{try{let c=document.createElement('canvas');c.width=c.height=256;let cc=c.getContext('2d');cc.drawImage(img,0,0,256,256);tileSet.set(x+','+y,cc.getImageData(0,0,256,256).data);resolve()}catch(e){reject(e)}};img.onerror=()=>reject(new Error('Elevation tile unavailable'));img.src='https://s3.amazonaws.com/elevation-tiles-prod/terrarium/'+z+'/'+x+'/'+y+'.png'})}
function sample(x,y){let a=tileSet.get(Math.floor(x)+','+Math.floor(y));if(!a)return NaN;let ix=Math.min(255,Math.floor((x-Math.floor(x))*256)),iy=Math.min(255,Math.floor((y-Math.floor(y))*256)),i=(iy*256+ix)*4;return a[i]*256+a[i+1]+a[i+2]/256-32768}
function toLocal(x,y,e){return [(x-(xmin+xmax)/2)/(xmax-xmin)*2,(y-(ymin+ymax)/2)/(xmax-xmin)*2,(e-min)/1000]}
function xyz(lat,lon){let x=tx(lon),y=ty(lat),e=sample(x,y);return Number.isFinite(e)?toLocal(x,y,e):null}
let screenScale=()=>Math.min(w*.42,h*.52)*zoom;
function project(a){let x=a[0]*Math.cos(bearing)-a[1]*Math.sin(bearing),y=a[0]*Math.sin(bearing)+a[1]*Math.cos(bearing);return [w/2+x*screenScale(),h*.52+(y*Math.cos(pitch)-a[2]*ex*Math.sin(pitch))*screenScale(),y*Math.sin(pitch)+a[2]*ex*Math.cos(pitch)]}
function mix(a,b,t){return Math.round(a+(b-a)*t)}
function color(e,shade){let t=Math.max(0,Math.min(1,(e-min)/Math.max(1,max-min)));let p=t<.55?[95,137,107]:[176,177,123],r=t<.55?t/.55:(t-.55)/.45,q=t<.55?[176,177,123]:[226,217,179];return 'rgb('+p.map((v,i)=>Math.max(0,Math.min(255,Math.round(mix(v,q[i],r)*shade)))).join(',')+')'}
function lineDraw(points,col,weight){ctx.beginPath();let open=false;for(const coord of points){let p=xyz(coord[0],coord[1]);if(!p){open=false;continue}if(Math.abs(p[0])>1.04||Math.abs(p[1])>1.45){open=false;continue}let s=project([p[0],p[1],p[2]+.0015]);if(!open){ctx.moveTo(s[0],s[1]);open=true}else ctx.lineTo(s[0],s[1])}ctx.strokeStyle=col;ctx.lineWidth=weight;ctx.stroke()}
function draw(){if(!w||!h)return;ctx.clearRect(0,0,w,h);let grad=ctx.createLinearGradient(0,0,0,h);grad.addColorStop(0,'#e7eee0');grad.addColorStop(1,'#adbeaf');ctx.fillStyle=grad;ctx.fillRect(0,0,w,h);
if(!mesh){ctx.fillStyle='#445e52';ctx.font='16px system-ui';ctx.textAlign='center';ctx.fillText('Elevation mesh will appear when elevation data loads.',w/2,h/2);return}
let faces=[];for(let j=0;j<A-1;j++)for(let i=0;i<A-1;i++){let p=[mesh[j][i],mesh[j][i+1],mesh[j+1][i+1],mesh[j+1][i]];let pp=p.map(o=>project(o.p)),depth=pp.reduce((a,v)=>a+v[2],0)/4;let e=p.reduce((a,v)=>a+v.e,0)/4,shade=1+Math.max(-.15,Math.min(.15,(p[0].e-p[2].e)*.006));faces.push({pp,depth,e,shade})}
faces.sort((a,b)=>a.depth-b.depth);for(const f of faces){ctx.beginPath();f.pp.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.closePath();ctx.fillStyle=color(f.e,f.shade);ctx.fill();ctx.strokeStyle='#385e4017';ctx.lineWidth=.5;ctx.stroke()}
const selected=E('terrainLayer').value,year=E('terrainYear').value;
if(selected==='all'){for(const lines of Object.values(S.roads))for(const l of lines)lineDraw(l,'#314e4765',.65)}
if(selected==='matched'){let groups=new Map();for(const d of S.mapped){let n=year?(d.counts[year]||0):d.total;if(n)groups.set(d.road,(groups.get(d.road)||0)+n)}for(const [road,n] of groups)for(const l of S.roads[road])lineDraw(l,n>=150?'#944323':n>=60?'#b78130':'#e3c66d',1.3+Math.min(2.6,Math.sqrt(n)/8))}
ctx.fillStyle='#1c4438';ctx.font='bold 13px system-ui';ctx.textAlign='left';let north=project(toLocal((xmin+xmax)/2,ymin,max));ctx.fillText('N',north[0]+4,north[1]-7);
E('terrainDirection').textContent='Bearing '+((Math.round(bearing*180/Math.PI)%360+360)%360)+'°';}
function resize(){let box=canvas.getBoundingClientRect(),dpr=Math.min(2,devicePixelRatio||1);w=box.width;h=box.height;canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);draw()}
new ResizeObserver(resize).observe(canvas);resize();
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY,bearing,pitch];canvas.setPointerCapture(e.pointerId)};canvas.onpointermove=e=>{if(drag){bearing=drag[2]+(e.clientX-drag[0])*.008;pitch=Math.max(.2,Math.min(1.42,drag[3]+(e.clientY-drag[1])*.006));draw()}};canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.onkeydown=e=>{if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();if(e.key==='ArrowLeft')bearing-=.12;if(e.key==='ArrowRight')bearing+=.12;if(e.key==='ArrowUp')pitch=Math.min(1.42,pitch+.07);if(e.key==='ArrowDown')pitch=Math.max(.2,pitch-.07);draw()}};
E('terrainEx').oninput=e=>{ex=+e.target.value;E('exValue').textContent=ex+'×';draw()};E('terrainZoom').oninput=e=>{zoom=+e.target.value;draw()};E('terrainYear').onchange=draw;E('terrainLayer').onchange=draw;E('terrainReset').onclick=()=>{bearing=.45;pitch=.92;zoom=1;ex=3;E('terrainEx').value=3;E('exValue').textContent='3×';E('terrainZoom').value=1;draw()};
let jobs=[];for(let x=Math.floor(xmin);x<=Math.floor(xmax);x++)for(let y=Math.floor(ymin);y<=Math.floor(ymax);y++)jobs.push(loadTile(x,y));
Promise.all(jobs).then(()=>{let samples=[];for(let j=0;j<A;j++){let row=[];for(let i=0;i<A;i++){let x=xmin+(xmax-xmin)*i/(A-1),y=ymin+(ymax-ymin)*j/(A-1);row.push({x,y,e:sample(x,y)})}samples.push(row)}let es=samples.flat().map(v=>v.e);if(es.some(v=>!Number.isFinite(v)))throw Error('Incomplete elevation data');min=Math.min(...es);max=Math.max(...es);mesh=samples.map(row=>row.map(o=>({p:toLocal(o.x,o.y,o.e),e:o.e})));status.textContent='Real elevation data · '+A+' × '+A+' sampled mesh · modern terrain';E('elevRange').textContent=Math.round(min)+'–'+Math.round(max)+' m sampled';draw()}).catch(()=>{status.textContent='Elevation tiles could not load. No simulated terrain is shown. Use the 2D map or reload with an internet connection.';E('elevRange').textContent='Unavailable';draw()})
})();
