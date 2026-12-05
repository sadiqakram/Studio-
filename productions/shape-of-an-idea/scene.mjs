import * as THREE from './node_modules/three/build/three.module.js';
import {createFrameClock} from '../../studio-runtime/runtime.mjs';
const clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>{x=clamp(x);return x*x*x*(10+x*(-15+6*x));};
const progress=(t,a,b)=>ease((t-a)/(b-a));
const mix=(a,b,q)=>a+(b-a)*q;
const face=new URLSearchParams(location.search).get('face')==='noto'?'Noto':'Amiri';
const W=1080,H=1920;
try {
await Promise.all(['Amiri','Noto','Inter'].map(f=>document.fonts.load('100px '+f)));
await document.fonts.ready;
const paperImage=await new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=reject;im.src='./assets/paper.jpg';});
const textureCanvas=document.createElement('canvas');textureCanvas.width=1536;textureCanvas.height=2176;
const ctx=textureCanvas.getContext('2d');
const paperMap=new THREE.CanvasTexture(textureCanvas);paperMap.colorSpace=THREE.SRGBColorSpace;paperMap.anisotropy=8;
const renderer=new THREE.WebGLRenderer({canvas:document.querySelector('#scene'),antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);renderer.setSize(W,H);renderer.setClearColor(0,0);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.VSMShadowMap;
const scene=new THREE.Scene();
const camera=new THREE.OrthographicCamera(-3.9375,3.9375,7,-7,.1,80);camera.position.set(0,0,18);camera.lookAt(0,0,0);
scene.add(new THREE.AmbientLight(0xffffff,1.35));
const key=new THREE.DirectionalLight(0xffedd8,2.3);key.position.set(-6,7,10);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.camera.left=-9;key.shadow.camera.right=9;key.shadow.camera.top=12;key.shadow.camera.bottom=-12;key.shadow.bias=-.0004;key.shadow.normalBias=.03;key.shadow.radius=7;key.shadow.blurSamples=12;scene.add(key);
const fill=new THREE.DirectionalLight(0xcfe1d1,.5);fill.position.set(5,-1,7);scene.add(fill);
const shadow=new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.ShadowMaterial({opacity:.13}));shadow.position.z=-.3;shadow.receiveShadow=true;scene.add(shadow);
const paper=new THREE.Group();scene.add(paper);
const geometry=new THREE.PlaneGeometry(6.15,8.7125,96,128);
const original=geometry.attributes.position.array.slice();
const front=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({map:paperMap,roughness:.94,metalness:0,side:THREE.FrontSide}));
front.castShadow=true;front.receiveShadow=true;paper.add(front);
const back=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({color:'#F6EFE3',roughness:.96,side:THREE.BackSide}));
back.castShadow=true;paper.add(back);
const headline=document.querySelector('#headline'),kicker=document.querySelector('#kicker'),service=document.querySelector('#service'),ending=document.querySelector('#ending');
for(const el of [headline,service,document.querySelector('#slogan'),document.querySelector('#end-brand')])el.style.fontFamily=face;
let paintKey='',inkAlpha=1;
function text(s,x,y,size,alpha=1,align='right',family=face) {
 ctx.save();ctx.globalAlpha=clamp(alpha)*inkAlpha;ctx.fillStyle='#304D40';ctx.font=size+'px '+family;ctx.textAlign=align;ctx.direction=family==='Inter'?'ltr':'rtl';ctx.fillText(s,x,y);ctx.restore();
}
function paint(t) {
 const unfold=progress(t,3.6,7.0),reveal=progress(t,.2,1.8),body=progress(t,6.8,7.8);
 const k=t.toFixed(4);
 inkAlpha=1-progress(t,14.8,15.8);
 if(k===paintKey)return;paintKey=k;
 ctx.globalAlpha=1;ctx.fillStyle='#F6EFE3';ctx.fillRect(0,0,1536,2176);
 ctx.save();ctx.globalAlpha=.14;ctx.globalCompositeOperation='multiply';ctx.drawImage(paperImage,0,0,1536,2176);ctx.restore();
 const gx=mix(680,1100,unfold),gy=mix(1110,425,unfold),sz=mix(410,290,unfold);
 ctx.save();ctx.beginPath();ctx.rect(1536*(1-reveal),0,1536,2176);ctx.clip();
 text('فكرة',gx,gy,sz,1,'center');ctx.restore();
 ctx.save();ctx.strokeStyle='#E6AD88';ctx.lineWidth=5;ctx.beginPath();const lineY=mix(1370,660,unfold);ctx.moveTo(1320,lineY);ctx.lineTo(mix(1320,216,progress(t,1.8,4.8)),lineY);ctx.stroke();ctx.restore();
 text('تستحق أن تُقرأ',1320,815,154,body);
 const rows=['بكلماتٍ أوضح،','وتفاصيلَ أهدأ،','وحضورٍ يليق بها.'];
 rows.forEach((s,i)=>text(s,1320,1110+i*208,136,progress(t,7.2+i*.32,8.1+i*.32)));
 ctx.save();ctx.globalAlpha=body;ctx.strokeStyle='#A9BBA2';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(216,1778);ctx.lineTo(1320,1778);ctx.stroke();ctx.restore();
 text('مكتب ورقة',1320,1910,78,body);
 text('01',216,1910,56,body,'left','Inter');
 paperMap.needsUpdate=true;
}
function seek(t) {
 paint(t);
 const q=progress(t,3.6,7.2),lift=progress(t,13.8,17.2);
 const curl=mix(.9,.08,q)+.35*Math.sin(lift*Math.PI);
 const arr=geometry.attributes.position.array;
 for(let i=0;i<arr.length;i+=3){
  const ox=original[i],oy=original[i+1],u=(ox+3.075)/6.15,v=(oy+4.35625)/8.7125;
  const start=-1.7;const dx=Math.max(0,ox-start);const theta=dx/4.775*curl;
  arr[i]=ox>start?start+Math.sin(theta)/Math.max(.0001,curl)*4.775:ox;
  arr[i+1]=oy;
  arr[i+2]=ox>start?(1-Math.cos(theta))/Math.max(.0001,curl)*4.775:0;
  arr[i+2]+=.08*Math.sin(u*Math.PI)*Math.sin(v*Math.PI)+.04*Math.sin(t*.5+v*2)*Math.sin(u*Math.PI);
 }
 geometry.attributes.position.needsUpdate=true;geometry.computeVertexNormals();
 paper.rotation.set(mix(-.2,.025,q)+lift*.22,mix(-.18,-.025,q)-lift*.15,mix(-.16,.025,q)-lift*.02);
 const scale=mix(.93,1,q)*(1+lift*3.6);
 paper.position.set(mix(.5,0,q)*(1-lift)+1.5*lift*scale,mix(-1.7,-.55,q)*(1-lift)-2.33*lift*scale,lift*5);
 paper.scale.setScalar(scale);
 const end=progress(t,16.4,17.4);ending.style.opacity=end;
 const intro=1-progress(t,3.45,4.15),second=progress(t,4.15,4.8)*(1-progress(t,13.6,14.5));
 headline.textContent=t<4.15?'تبدأ بفكرة.':'نمنح المعنى مساحته.';
 headline.style.fontSize=t<4.15?'150px':'103px';
 headline.style.opacity=t<4.15?intro:second;
 headline.style.transform='translateY('+((1-(t<4.15?progress(t,0,.8):progress(t,4.15,4.8)))*28)+'px)';
 kicker.style.opacity=intro*.86;document.querySelector('#masthead').style.opacity=1-progress(t,13.3,14.2);
 service.style.opacity=progress(t,8,9)*(1-progress(t,13.5,14.5));
 const eq=progress(t,17.15,18.2);
 for(const id of ['end-brand','end-en','slogan','rule','handle']) {
  const el=document.getElementById(id);el.style.opacity=eq;el.style.transform='translateY('+(24*(1-eq))+'px)';
 }
 renderer.render(scene,camera);
 window.inspect={time:t,face,renderer:renderer.info.render,headline:headline.textContent,slogan:document.querySelector('#slogan').innerText.replace(/\s+/g,' ')};
}
window.clock=createFrameClock({fps:30,tracks:[{seek,destroy(){}}]});window.clock.seek(0);window.ready=true;
} catch(e) {window.initError=String(e.stack||e);}
