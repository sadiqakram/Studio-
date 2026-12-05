import React from 'react';
import {AbsoluteFill,Audio,Composition,Easing,Img,interpolate,registerRoot,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';
const C={ink:'#304D40',cream:'#F6EFE3',sage:'#A9BBA2',olive:'#657D63',peach:'#E6AD88',white:'#FFFDF7'};
const AR='"Noto Sans Arabic",sans-serif',EN='Inter,sans-serif';
const slogan='أفكارك ويا ورقة تتحول حقيقة';
const clamp=(x:number)=>Math.min(1,Math.max(0,x));
const p=(t:number,a:number,b:number)=>interpolate(t,[a,b],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.bezier(.26,.8,.25,1)});
const mix=(a:number,b:number,v:number)=>a+(b-a)*v;
const rtl=(size:number,weight=700):React.CSSProperties=>({fontFamily:AR,fontSize:size,fontWeight:weight,lineHeight:1.6,direction:'rtl',textAlign:'right',letterSpacing:0,color:C.ink});
const center:React.CSSProperties={display:'flex',alignItems:'center',justifyContent:'center'};
const abs=(left:number,top:number,width:number,height?:number):React.CSSProperties=>({position:'absolute',left,top,width,height});
const headings=['المقدمة','منهج البحث','النتائج'];
const body=[['يهدف هذا البحث التجريبي إلى توضيح','أثر تنظيم النص في سهولة القراءة.'],['نقارن بين نسختين من مستند واحد،','مع المحافظة على المعنى والمحتوى.'],['يساعد التسلسل البصري القارئ','على الوصول إلى المعلومة بوضوح.']];
const steps=[['01','العناوين','وحّد مستويات العناوين'],['02','الهوامش','اضبط الهوامش والتباعد'],['03','الفهرس','أنشئ فهرساً قابلاً للتحديث']];
function Branch({flip=false}:{flip?:boolean}){return <svg viewBox="0 0 180 240" width="180" height="240" style={{transform:flip?'scaleX(-1)':'none'}}><path d="M20 225 Q80 135 140 36" fill="none" stroke={C.olive} strokeWidth="3"/>{[[62,157,-30],[87,119,25],[111,77,-28]].map(([x,y,r],i)=><g key={i} transform={`translate(${x} ${y}) rotate(${r})`}><ellipse cx="-13" cy="-14" rx="13" ry="25" fill={C.sage}/><ellipse cx="16" cy="-12" rx="12" ry="22" fill={C.olive}/></g>)}<g transform="translate(141 36)">{[0,72,144,216,288].map(a=><ellipse key={a} cy="-11" rx="7" ry="12" fill={C.peach} transform={'rotate('+a+')'}/>)}<circle r="5" fill={C.olive}/></g></svg>}
function Outro({t,logo}:{t:number,logo:boolean}){const q=p(t,17.2,18.2);return <AbsoluteFill style={{background:C.cream,opacity:q,transform:'translateY('+((1-q)*50)+'px)',color:C.ink}}><div style={{...abs(84,205,912),...rtl(37,600),textAlign:'center'}}>حلول أكاديمية ومكتبية ورقمية</div><div style={{...abs(270,365,540,540),...center}}>{logo?<Img src={staticFile('private/logo.png')} style={{width:'100%',height:'100%',objectFit:'contain'}}/>:null}</div><div style={{...abs(82,970,916),...rtl(76),textAlign:'center'}}>{slogan}</div><div style={{...abs(84,1240,912),fontFamily:EN,fontSize:52,fontWeight:750,textAlign:'center',color:C.ink}}>@WaraqaOffice</div><div style={{...abs(62,1365,180),opacity:.8}}><Branch/></div><div style={{...abs(838,1365,180),opacity:.8}}><Branch flip/></div></AbsoluteFill>}
function Research({logo=false}:{logo?:boolean}){const f=useCurrentFrame(),{fps}=useVideoConfig(),t=f/fps;
const enter=p(t,0,.65),format=p(t,3.5,5.6),margin=p(t,7.4,9.4),toc=p(t,11.1,13.6),finish=p(t,15.3,16.7);
const side=mix(25,80,margin),width=760-2*side;
const active=t<7.4?0:t<11.1?1:2;
const stepQ=p(t,active===0?3.25:active===1?7.15:10.85,active===0?3.8:active===1?7.7:11.4);
const show=p(t,2.6,3.4),done=p(t,15.2,16.1);
return <AbsoluteFill style={{background:C.cream,color:C.ink,fontFamily:AR,overflow:'hidden'}}>
<div style={{...abs(84,95,912),fontFamily:EN,fontSize:27,fontWeight:750,letterSpacing:1.7,display:'flex',justifyContent:'space-between'}}><span>WARAQA OFFICE</span><span>RESEARCH / 018</span></div>
<div style={{...abs(84,215,912),...rtl(mix(89,58,show)),opacity:enter,transform:'translateY('+((1-enter)*36)+'px)'}}>{t<2.9?'بحثك قوي… بس شكله مو مرتّب؟':t<15.3?steps[active][1]:'بحث منظم. فكرة أوضح.'}</div>
<div style={{...abs(84,460,912),...rtl(37,600),opacity:show*(1-done),textAlign:'right'}}>{steps[active][0]} / {steps[active][2]}</div>
<div style={{...abs(160,570,760,930),borderRadius:18,background:C.white,boxShadow:'0 24px 50px #304D4030',overflow:'hidden',transform:'translateY('+mix(60,0,enter)+'px) rotate('+mix(-3.2,0,format)+'deg) scale('+mix(1,.9,finish)+')',transformOrigin:'center top'}}>
<div style={{...abs(side,30,width),...rtl(mix(39,53,format)),fontWeight:Math.round(mix(400,800,format)),textAlign:format>.5?'center':'right'}}>تنظيم البحث الأكاديمي</div>
<div style={{...abs(side,120,width),...rtl(24,500),textAlign:'center'}}>مثال توضيحي — محتوى تجريبي</div>
{[0,1,2].map(i=>{const y=185+i*mix(162,152,margin)+toc*225;
return <div key={i} style={{...abs(side,y,width),transform:'translateX('+mix([14,-19,30][i],0,format)+'px)'}}><div style={{...rtl(mix([28,40,24][i],36,format),Math.round(mix(400,800,format))),color:format>.55?C.ink:C.olive,borderBottom:format>.65?'2px solid '+C.sage:'none',paddingBottom:mix(0,8,format)}}>{headings[i]}</div><div style={{...rtl(25,400),lineHeight:mix(1.05,1.65,margin),marginTop:mix(4,10,margin)}}>{body[i].map(line=><div key={line}>{line}</div>)}</div></div>})}
<div style={{...abs(side,184,width,210),opacity:toc,transform:'translateY('+((1-toc)*-50)+'px)',background:C.cream,borderRadius:10,padding:18,boxSizing:'border-box'}}><div style={{...rtl(32,800)}}>الفهرس</div>{headings.map((h,i)=><div key={h} style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:8,...rtl(24,500),lineHeight:1.5}}><span>{h}</span><span style={{flex:1,borderBottom:'2px dotted '+C.olive}}/><span>{i+1}</span></div>)}</div>
<div style={{...abs(30,878,700),fontFamily:EN,color:C.olive,fontSize:22,textAlign:'center'}}>01</div>
{t>=7.4&&t<10.9&&<><div style={{...abs(side-8,155,2,700),background:C.peach,opacity:stepQ}}/><div style={{...abs(760-side+6,155,2,700),background:C.peach,opacity:stepQ}}/><div style={{...abs(5,160,side-10,30),fontFamily:EN,fontSize:16,color:C.ink,textAlign:'center'}}>2.5 cm</div></>}
</div>
<div style={{...abs(84,1510,912),display:'flex',gap:14}}>{steps.map(([n,title],i)=><div key={n} style={{flex:1,padding:'15px 8px',borderRadius:18,background:i<=active&&t>3.2?C.sage:C.white,border:'1px solid '+C.olive,...rtl(29,700),textAlign:'center',opacity:show}}>{title}{t>([5.6,9.4,13.6][i])?' ✓':''}</div>)}</div>
<div style={{...abs(84,1610,912),...rtl(38,600),textAlign:'center',opacity:done}}>نفس المحتوى، لكن بصورة احترافية.</div>
<Outro t={t} logo={logo}/></AbsoluteFill>}
function Reading({logo=false}:{logo?:boolean}){const f=useCurrentFrame(),{fps}=useVideoConfig(),t=f/fps;
const open=p(t,1.3,3.7),turn1=p(t,4.1,5.0),turn2=p(t,11.1,12.1),close=p(t,16.4,17.2);
const stage=t<5?0:t<12.1?1:2;
const captions=['من يروي الحكاية؟','أين ومتى تجري الأحداث؟','ما الصراع الذي يحرّك القصة؟'];
const labels=['الراوي','الزمان والمكان','الصراع'];
const sample=['عدتُ إلى المكتبة القديمة.','في بغداد، مساء يوم ممطر.','وجدتُ رسالة لم يكن ينبغي لي فتحها.'];
const q=p(t,stage===0?3:stage===1?5:12.1,stage===0?3.7:stage===1?5.8:12.9);
const turn=(t>=4.1&&t<5)?turn1:(t>=11.1&&t<12.1)?turn2:-1;
return <AbsoluteFill style={{background:C.ink,color:C.cream,fontFamily:AR,overflow:'hidden'}}>
<div style={{...abs(84,95,912),fontFamily:EN,fontSize:27,fontWeight:750,letterSpacing:1.7,display:'flex',justifyContent:'space-between'}}><span>WARAQA OFFICE</span><span>LITERATURE / 011</span></div>
<div style={{...abs(84,215,912),...rtl(80),color:C.cream,textAlign:'center',opacity:p(t,0,.7)}}>{t<3?'كيف تبدأ قراءة رواية؟':captions[stage]}</div>
<div style={{...abs(100,590,880,740),perspective:1800,transform:'translateY('+mix(0,130,close)+'px) scale('+mix(1,.80,close)+')'}}>
<div style={{...abs(20,25,840,690),background:'#577154',borderRadius:28,boxShadow:'0 35px 85px #0006'}}/>
<div style={{...abs(40,40,800,650),background:C.white,borderRadius:'18px 25px 25px 18px',overflow:'hidden',display:'flex'}}>
<div style={{width:'50%',padding:30,background:'linear-gradient(90deg,#FFFDF7,#F2E8D7)',boxSizing:'border-box'}}><div style={{...rtl(27,700),marginBottom:35}}>مقتطف تخيلي</div><div style={{...rtl(39,500),opacity:q}}>{sample[stage]}</div>{stage===1&&<svg viewBox="0 0 300 180" width="100%" style={{marginTop:24}}><path d="M0 150 Q100 65 300 145" stroke={C.olive} strokeWidth="3" fill="none"/>{[35,100,165,230].map((x,i)=><rect key={i} x={x} y={60-i*5} width="42" height={70+i*5} rx="3" fill={C.sage}/>)}<circle cx="245" cy="26" r="18" fill={C.peach}/></svg>}{stage===2&&<div style={{marginTop:40,height:170,background:C.cream,border:'2px solid '+C.olive,transform:'rotate(-5deg)',...center}}><svg viewBox="0 0 200 120" width="180"><path d="M8 10H192V110H8Z M8 10L100 70L192 10" fill="none" stroke={C.olive} strokeWidth="5"/></svg></div>}</div>
<div style={{width:'50%',padding:30,background:'linear-gradient(90deg,#F2E8D7,#FFFDF7)',boxSizing:'border-box',borderLeft:'3px solid #DCCBB5'}}><div style={{...rtl(30,800),color:C.olive}}>مفاتيح القراءة</div><div style={{marginTop:40,...rtl(52,800),transform:'translateY('+((1-q)*28)+'px)',opacity:q}}>{labels[stage]}</div><div style={{marginTop:34,height:5,width:(q*100)+'%',background:C.peach}}/><div style={{...rtl(34,500),marginTop:40,opacity:q}}>{['صوت ينقل الأحداث','سياق يصنع الجو','سؤال يدفع الحكاية'][stage]}</div></div></div>
<div style={{...abs(40,40,400,650),background:C.olive,borderRadius:'18px 0 0 18px',transformOrigin:'right center',transform:'rotateY('+mix(0,-176,open)+'deg)',backfaceVisibility:'hidden',...center,flexDirection:'column',color:C.cream,border:'2px solid '+C.peach}}><div style={{...rtl(53),color:C.cream,textAlign:'center'}}>مفاتيح<br/>قراءة الرواية</div><div style={{width:160,height:3,background:C.peach,marginTop:45}}/></div>
{turn>=0&&<div style={{...abs(440,40,400,650),borderRadius:'0 20px 20px 0',background:'linear-gradient(90deg,#F2E8D7,#FFFDF7)',transformOrigin:'left center',transform:'rotateY('+(-180*turn)+'deg)',boxShadow:'0 6px 28px #0002',backfaceVisibility:'hidden'}}/>}
</div>
<div style={{...abs(84,1390,912),display:'flex',gap:16}}>{labels.map((l,i)=><div key={l} style={{flex:1,padding:'18px 10px',borderRadius:16,background:i<=stage?C.sage:'#486652',...rtl(30),color:i<=stage?C.ink:C.cream,textAlign:'center'}}>{l}</div>)}</div>
<div style={{...abs(84,1550,912),...rtl(42,600),color:C.cream,textAlign:'center',opacity:p(t,15,16)}}>اقرأ بفضول، ودوّن ملاحظاتك.</div>
<Outro t={t} logo={logo}/></AbsoluteFill>}
const Film=({id,logo=false}:{id:number,logo?:boolean})=><AbsoluteFill><Audio src={staticFile('revision-audio/master-'+id+'.m4a')}/>{id===18?<Research logo={logo}/>:<Reading logo={logo}/>}</AbsoluteFill>;
registerRoot(()=> <>{[18,11].map(id=><Composition key={id} id={'Revision-'+id} component={Film} defaultProps={{id,logo:false}} width={1080} height={1920} durationInFrames={660} fps={30}/>)}</>);
