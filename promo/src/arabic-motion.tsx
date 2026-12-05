import React from 'react';
import {AbsoluteFill,Composition,Easing,interpolate,registerRoot,Sequence,useCurrentFrame,useVideoConfig} from 'remotion';
export const C={ink:'#304D40',cream:'#F6EFE3',sage:'#A9BBA2',olive:'#657D63',peach:'#E6AD88',white:'#FFFDF7'};
export const SLOGAN='أفكارك ويا ورقة تتحول حقيقة';
export const font='"Noto Sans Arabic",sans-serif';
export const ar=(size:number,weight=700):React.CSSProperties=>({fontFamily:font,fontSize:size,fontWeight:weight,lineHeight:1.7,direction:'rtl',unicodeBidi:'isolate',letterSpacing:0});
export const progress=(f:number,a:number,b:number)=>interpolate(f,[a,b],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.bezier(.25,.8,.25,1)});
export const ArabicMotion:React.FC<{text:string,variant:'wipe'|'rise'|'focus'|'underline'|'word-reveal',size?:number,color?:string}> =({text,variant,size=82,color=C.ink})=>{
 const f=useCurrentFrame(),{fps}=useVideoConfig();const p=progress(f,0,fps*.8);
 const base={...ar(size),color,textAlign:'right' as const,whiteSpace:'normal' as const};
 // Whole shaped text remains in one DOM text node; no Arabic letter splitting.
 if(variant==='word-reveal'){
   const words=text.split(' ');
   return <div dir="rtl" lang="ar" style={{...base,display:'flex',flexWrap:'wrap',justifyContent:'flex-start',gap:'0 .25em'}}>{words.map((w,i)=>{const q=progress(f,i*fps*.14,i*fps*.14+fps*.65);return <span key={i} style={{whiteSpace:'nowrap',opacity:q,transform:'translateY('+((1-q)*22)+'px)'}}>{w}</span>})}</div>
 }
 return <div dir="rtl" lang="ar" style={{position:'relative',overflow:'hidden',paddingBottom:variant==='underline'?16:0}}><div style={{...base,clipPath:variant==='wipe'?'inset(0 0 0 '+((1-p)*100)+'%)':undefined,transform:variant==='rise'?'translateY('+((1-p)*95)+'px)':variant==='focus'?'scale('+(.96+.04*p)+')':undefined,transformOrigin:'right center',opacity:variant==='rise'||variant==='focus'?p:1,filter:variant==='focus'?'blur('+((1-p)*8)+'px)':undefined}}>{text}</div>{variant==='underline'&&<div style={{position:'absolute',right:0,bottom:0,height:7,width:p*100+'%',background:C.peach,borderRadius:4}}/>}</div>
};
const variants=['wipe','rise','focus','underline','word-reveal'] as const;
export function ArabicQA(){const f=useCurrentFrame();return <AbsoluteFill style={{background:C.cream,color:C.ink,padding:'160px 88px',fontFamily:font}}><div style={{fontFamily:'Inter,sans-serif',fontSize:29,fontWeight:700}}>WARAQA OFFICE / ARABIC MOTION</div><div style={{marginTop:100}}>{variants.map((v,i)=><Sequence key={v} from={i*90} durationInFrames={90} layout="none"><div style={{fontFamily:'Inter,sans-serif',fontSize:38,fontWeight:700,marginBottom:80}}>{i+1} / {v}</div><ArabicMotion text="البحث العلمي يبدأ بسؤالٍ واضح" variant={v} size={96}/><div style={{marginTop:130}}><ArabicMotion text="اللغة والترجمة والأدب" variant={v} size={68}/></div><div style={{marginTop:120,...ar(44,500)}}>APA 7 — توثيق المصادر</div></Sequence>)}</div><div style={{position:'absolute',left:88,right:88,bottom:220,...ar(58),textAlign:'center',borderTop:'2px solid '+C.olive,paddingTop:48}}>{SLOGAN}</div></AbsoluteFill>}
registerRoot(()=> <Composition id="ArabicMotionQA" component={ArabicQA} width={1080} height={1920} fps={30} durationInFrames={450}/>);
