/* Minimal original vector fixture, only for engine verification.
 * Use this as a structural example, not as a creative benchmark. */
const ease={i:{x:[.33],y:[1]},o:{x:[.67],y:[0]}};
const fixed=k=>({a:0,k});
const animated=(a,b)=>({a:1,k:[{t:0,s:[a],e:[b],...ease},{t:59,s:[b]}]});
export const animationData={
 v:"5.13.0",fr:30,ip:0,op:60,w:360,h:360,nm:"Original stroke fixture",ddd:0,assets:[],
 layers:[{ddd:0,ind:1,ty:4,nm:"Paper ring",sr:1,ks:{o:fixed(100),r:fixed(0),p:fixed([180,180,0]),a:fixed([0,0,0]),s:fixed([100,100,100])},ao:0,
 shapes:[{ty:"el",p:fixed([0,0]),s:fixed([230,230]),nm:"Circle",d:1},{ty:"st",c:fixed([.34,.49,.35,1]),o:fixed(100),w:fixed(18),lc:2,lj:2,nm:"Olive stroke"},{ty:"tm",s:fixed(0),e:animated(0,100),o:fixed(0),m:1,nm:"Animated trim"}],
 ip:0,op:60,st:0,bm:0}]
};
