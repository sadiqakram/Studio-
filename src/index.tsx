import React, {Suspense} from 'react';
import {AbsoluteFill, Audio, Composition, Easing, interpolate, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {Physics, RigidBody} from '@react-three/rapier';
const colors={paper:'#F7EFE1',sage:'#A8B69C',ink:'#314A40',peach:'#E8AD86'};
const ease=Easing.inOut(Easing.cubic);
type Props={arabic:string;english:string;subtitle:string;music:boolean};
const defaults={arabic:'أفكارك ورقة حلوة أحلى',english:'WaraqaOffice',subtitle:'Academic · Office · Digital',music:true};
function Studio({arabic,english,subtitle,music}:Props){
 const f=useCurrentFrame(),{fps}=useVideoConfig(); const t=f/fps;
 const enter=interpolate(t,[0,1.4],[0,1],{easing:ease,extrapolateLeft:'clamp',extrapolateRight:'clamp'});
 const reveal=interpolate(t,[1.2,2.5],[0,1],{easing:ease,extrapolateLeft:'clamp',extrapolateRight:'clamp'});
 return <AbsoluteFill style={{background:colors.paper,color:colors.ink,fontFamily:'Noto Sans Arabic, Noto Sans, sans-serif',alignItems:'center',justifyContent:'center'}}>
 {music&&<Audio src={staticFile('score.wav')} volume={0.32}/>}
 <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}>{[0,1,2,3,4].map(i=><g key={i} transform={'translate('+ (70+i*48) +' '+(1550+i*65)+') rotate('+(-25+i*8+Math.sin(t+i)*3)+')'} opacity={enter*.65}><path d="M0 0 Q40 -90 110 -140" fill="none" stroke={colors.sage} strokeWidth="4"/><ellipse cx="45" cy="-70" rx="21" ry="45" fill={colors.sage} transform="rotate(35 45 -70)"/><ellipse cx="88" cy="-116" rx="18" ry="35" fill={colors.peach} transform="rotate(40 88 -116)"/></g>)}</svg>
 <div style={{opacity:enter,transform:'translateY('+((1-enter)*65)+'px)',width:390,height:390,borderRadius:95,background:'#FFFBF4',boxShadow:'0 24px 80px #314A4020',display:'grid',placeItems:'center'}}>
 <svg width="270" height="270" viewBox="0 0 270 270"><rect x="54" y="28" width="164" height="208" rx="20" fill={colors.sage}/><rect x="74" y="47" width="124" height="168" rx="12" fill={colors.paper}/>{[0,1,2].map(i=><rect key={i} x="91" y={86+i*33} width={85*reveal} height="7" rx="3" fill={colors.ink}/>)}<circle cx="207" cy="207" r="34" fill={colors.peach}/><path d="M190 207l12 12 24-26" stroke={colors.ink} strokeWidth="6" fill="none" strokeLinecap="round"/></svg></div>
 <div style={{opacity:reveal,transform:'translateY('+((1-reveal)*35)+'px)',textAlign:'center',marginTop:68,width:'90%'}}><div dir="rtl" style={{fontSize:65,fontWeight:700,lineHeight:1.8}}>{arabic}</div><div style={{fontSize:61,fontWeight:700,letterSpacing:-2}}>{english}</div><div style={{fontSize:33,marginTop:32}}>{subtitle}</div></div>
 </AbsoluteFill>;
}
function ThreeDemo(){const f=useCurrentFrame(),{width,height,fps}=useVideoConfig();return <AbsoluteFill><ThreeCanvas width={width} height={height} camera={{position:[0,0,6],fov:42}}><color attach="background" args={[colors.paper]}/><ambientLight intensity={2}/><directionalLight position={[3,4,5]} intensity={3}/><Suspense fallback={null}><Physics gravity={[0,0,0]} paused><RigidBody type="fixed" colliders="cuboid"><mesh rotation={[0.3,f/fps*0.7,0.15]}><boxGeometry args={[1.5,1.8,.28]}/><meshStandardMaterial color={colors.sage} roughness={.55}/></mesh></RigidBody></Physics></Suspense></ThreeCanvas></AbsoluteFill>}
function Root(){return <><Composition id="Waraqa30" component={Studio} width={1080} height={1920} fps={30} durationInFrames={120} defaultProps={defaults}/><Composition id="Waraqa60" component={Studio} width={1080} height={1920} fps={60} durationInFrames={240} defaultProps={defaults}/><Composition id="ThreePhysics" component={ThreeDemo} width={1080} height={1920} fps={30} durationInFrames={60}/></>}
registerRoot(Root);
