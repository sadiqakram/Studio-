import React from 'react';
import {AbsoluteFill,Audio,Composition,Img,interpolate,Easing,registerRoot,staticFile,useCurrentFrame} from 'remotion';
import {C,ar,SLOGAN} from './arabic-components';
const EN='Inter,sans-serif';
const p=(f:number,a:number,b:number)=>interpolate(f,[a,b],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.bezier(.22,.75,.26,1)});
const pos=(left:number,top:number,width:number):React.CSSProperties=>({position:'absolute',left,top,width});
const A=({children,size=58,color=C.ink}:{children:React.ReactNode,size?:number,color?:string})=><div dir="rtl" lang="ar" style={{...ar(size,700),color,textAlign:'center',lineHeight:1.6}}>{children}</div>;
const E=({children,size=64,color=C.ink}:{children:React.ReactNode,size?:number,color?:string})=><div dir="ltr" lang="en" style={{fontFamily:EN,fontSize:size,fontWeight:750,color,textAlign:'center',lineHeight:1.2}}>{children}</div>;
// Verified transparent PNGs, not a simulated 3D character. Ping-pong the source frames.
export const TeacherLayer=({frame,left=40,top=650,width=465}:{frame:number,left?:number,top?:number,width?:number})=>{
 const n=((frame%88)+88)%88;const i=n<=44?n+1:89-n;
 return <Img src={staticFile('hybrid/teacher/frame-'+String(i).padStart(4,'0')+'.png')} style={{...pos(left,top,width),height:width*960/540,objectFit:'contain'}}/>;
};
const Outro=({logo}:{logo:boolean})=><AbsoluteFill style={{background:C.cream,color:C.ink}}>
 <div style={{...pos(90,220,900)}}><A size={38}>حلول أكاديمية ومكتبية ورقمية</A></div>
 {logo?<Img src={staticFile('private/logo.png')} style={{...pos(300,450,480),height:480,objectFit:'contain',borderRadius:240}}/>:<div style={{...pos(90,640,900)}}><E size={70}>WARAQA OFFICE</E></div>}
 <div style={{...pos(80,1040,920)}}><A size={70}>{SLOGAN}</A></div><div style={{...pos(90,1330,900)}}><E size={45}>@WaraqaOffice</E></div>
 <svg viewBox="0 0 200 170" style={{position:'absolute',left:72,bottom:190,width:160}}><path d="M12 155 Q84 75 167 15" stroke={C.olive} strokeWidth="4" fill="none"/>{[0,1,2].map(i=><g key={i} transform={'translate('+(50+i*34)+' '+(114-i*32)+')'}><ellipse cx="-12" cy="-9" rx="19" ry="8" fill={C.sage} transform="rotate(35)"/><ellipse cx="16" cy="3" rx="17" ry="8" fill={C.peach} transform="rotate(-35)"/></g>)}</svg>
 </AbsoluteFill>;
function Hybrid({logo=false}:{logo?:boolean}){
 const f=useCurrentFrame(),phase=f<69?0:f<159?1:f<249?2:3;
 const start=[0,69,159,249][phase];const q=p(f,start,start+15);
 const closing=p(f,330,344);
 const bar=p(f,0,330);
 const isHook=phase===0,recap=phase===3;
 const tone=phase===2?C.peach:C.sage;
 return <AbsoluteFill style={{background:C.cream,color:C.ink,overflow:'hidden',fontFamily:EN}}>
 <Audio src={staticFile('hybrid/master.m4a')}/>
 <div style={{...pos(76,92,928),display:'flex',justifyContent:'space-between',fontSize:26,fontWeight:750,letterSpacing:1.1}}><span>WARAQA OFFICE</span><span>ENGLISH / 007</span></div>
 <div style={{...pos(76,148,928),height:5,background:C.sage}}><div style={{height:5,width:(bar*100)+'%',background:C.olive}}/></div>
 <div style={{...pos(76,238,928),opacity:q,transform:'translateY('+((1-q)*40)+'px)'}}>
 {isHook?<><A size={78}>نقطة بداية لو مدة؟</A><div style={{marginTop:32}}><E size={100}>since <span style={{color:C.olive}}>vs</span> for</E></div></>:recap?<A size={78}>احفظ الفرق</A>:<><E size={110}>{phase===1?'since':'for'}</E><div style={{marginTop:18}}><A size={60}>{phase===1?'نقطة البداية':'المدة الزمنية'}</A></div></>}
 </div>
 <div style={{...pos(60,580,960),height:850,background:tone,borderRadius:46,overflow:'hidden'}}>
 <div style={{position:'absolute',left:22,bottom:34,width:425,height:160,background:C.cream,borderRadius:'50%',opacity:.55}}/>
 <TeacherLayer frame={f} left={24} top={116} width={422}/>
 <div style={{...pos(466,108,448),background:C.white,borderRadius:30,padding:'34px 21px',boxSizing:'border-box',opacity:q,transform:'translateY('+((1-q)*32)+'px)'}}>
 {isHook?<><E size={46}>I have studied</E><div style={{height:3,background:C.sage,margin:'32px 0'}}/><A size={41}>شلون نكمل الجملة؟</A></>:recap?<><E size={50}>since</E><A size={40}>نقطة البداية</A><div style={{height:3,background:C.sage,margin:'28px 0'}}/><E size={50}>for</E><A size={40}>المدة</A></>:<><E size={55}>{phase===1?'since Monday':'for three days'}</E><div style={{height:3,background:tone,margin:'34px 0'}}/><A size={43}>{phase===1?'منذ الاثنين':'لمدة ثلاثة أيام'}</A></>}
 </div>
 {!isHook&&!recap&&<svg viewBox="0 0 440 135" style={{position:'absolute',left:462,top:555,width:448}}><line x1="20" y1="60" x2="410" y2="60" stroke={C.ink} strokeWidth="5" strokeLinecap="round"/>{phase===1?<><circle cx="105" cy="60" r={12+5*Math.sin(f*.12)**2} fill={C.ink}/><path d="M105 22V45" stroke={C.ink} strokeWidth="4"/><text x="105" y="17" fill={C.ink} fontSize="19" textAnchor="middle" fontFamily={EN}>MON</text></>:<><rect x="62" y="40" width={300*q} height="40" rx="19" fill={C.olive}/>{[62,162,262,362].map(x=><circle key={x} cx={x} cy="60" r="6" fill={C.ink}/>)}</>}<text x="400" y="111" textAnchor="end" fill={C.ink} fontSize="19" fontFamily={EN}>NOW</text></svg>}
 </div>
 <div style={{...pos(80,1510,920),opacity:q}}><A size={48}>{isHook?'كلمتان، واستعمالان مختلفان':recap?'جرّبهن بجملة من عندك':phase===1?'من وقت محدد إلى الآن':'نحسب طول الفترة'}</A></div>
 <div style={{...pos(80,1700,920),fontSize:25,fontWeight:700,textAlign:'center'}}>WARAQA ENGLISH</div>
 {f>=330&&<div style={{position:'absolute',inset:0,opacity:closing}}><Outro logo={logo}/></div>}
 </AbsoluteFill>;
}
registerRoot(()=> <Composition id="Hybrid07" component={Hybrid} defaultProps={{logo:false}} width={1080} height={1920} fps={30} durationInFrames={420}/>);
