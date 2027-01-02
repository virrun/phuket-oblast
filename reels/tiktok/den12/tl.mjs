import pkg from '@theatre/core'; import {execSync} from 'child_process'; import fs from 'fs'; const {getProject,createRafDriver,types}=pkg
const [S,END]=JSON.parse(execSync('python3 film.py times')+''), FPS=30, len=Math.ceil(END)+1
// [время, значение, тип]: s плавно, o резкий вылет с мягкой посадкой, i разгон
const H={s:[.45,0,.55,1],o:[.12,.6,.2,1],i:[.6,0,.9,.6]}
const L=Math.log, LAND=.42, DROP=S[3]+.35, SPL=DROP+.55, WIDE=S[5]+2.35, DIG=S[7]-.05, T={Cam:{
 x:[[0,880],[.7,822,'o'],[S[1]-.15,818],[S[1]+.4,770,'s'],[S[2]-.1,772],[S[2]+.5,800,'s'],[S[3]-.15,806],[S[3]+.35,822,'s'],[S[4]-.1,824],[S[4]+.4,770,'s'],[S[5]+.2,776],[WIDE-.1,780],[WIDE+.8,508,'s'],[S[6]-.3,508],[S[6]+.45,806,'s'],[DIG-.15,802],[DIG+.6,520,'s'],[S[7]+1.5,516],[S[7]+2.2,508,'s'],[END,508]],
 y:[[0,1150],[.7,1172,'o'],[S[1]-.15,1172],[S[1]+.4,1190,'s'],[S[2]-.1,1190],[S[2]+.5,1172,'s'],[S[3]-.15,1172],[S[3]+.35,1182,'s'],[S[4]-.1,1180],[S[4]+.4,1176,'s'],[S[5]+.2,1172],[WIDE-.1,1168],[WIDE+.8,1000,'s'],[S[6]-.3,1000],[S[6]+.45,1172,'s'],[DIG-.15,1172],[DIG+.6,975,'s'],[S[7]+1.5,978],[S[7]+2.2,1000,'s'],[END,1000]],
 z:[[0,L(1.8)],[.7,L(2.05),'o'],[S[1]-.15,L(2.12)],[S[1]+.4,L(2.4),'s'],[S[2]-.1,L(2.45)],[S[2]+.5,L(2.1),'s'],[S[3]-.15,L(2.15)],[S[3]+.35,L(2.65),'s'],[S[4]-.1,L(2.8)],[S[4]+.4,L(2.25),'s'],[S[5]+.2,L(2.35),'s'],[WIDE-.1,L(2.4)],[WIDE+.8,L(1),'s'],[S[6]-.3,L(1)],[S[6]+.45,L(2.2),'s'],[DIG-.15,L(2.25)],[DIG+.6,L(1.9),'s'],[S[7]+1.5,L(1.95)],[S[7]+2.2,L(1),'s'],[END,L(1.03),'s']]},
 Pir:{x:[[0,985],[LAND,826,'s'],[S[4]+1.45,826],[S[4]+1.9,820,'s'],[S[6]-.3,820],[S[6]+.1,826,'s'],[END,826]],
  y:[[0,1105],[.1,1098],[LAND,1259,'i'],[LAND+.1,1253,'o'],[LAND+.22,1259,'i'],[S[3]+.02,1259],[S[3]+.16,1246,'o'],[S[3]+.32,1259,'i'],[END,1259]]},
 Crab:{x:[[0,722],[.4,722],[.62,712,'o'],[S[1]-.1,712],[S[1]+.25,724,'s'],[S[4]+.5,724],[S[4]+.95,694,'s'],[DIG,694],[DIG+.5,578,'s'],[END,578]],
  y:[[0,1259],[.42,1259],[.55,1218,'o'],[.75,1259,'i'],[DIG,1259],[DIG+.24,960,'o'],[DIG+.5,1052,'i'],[END,1052]]},
 Sab:{x:[[0,793],[DROP,793],[SPL,764,'s'],[END,764]],y:[[0,1221],[DROP,1221],[DROP+.18,1206,'o'],[SPL,1345,'i'],[END,1345]],r:[[0,-2.3],[DROP,-2.3],[SPL,-6,'s'],[END,-6]]}}
const tr={}; for(const o in T){tr[o]={trackIdByPropPath:{},trackData:{}}; for(const p in T[o]){const K=T[o][p]; tr[o].trackIdByPropPath[JSON.stringify([p])]=p
 tr[o].trackData[p]={type:'BasicKeyframedTrack',__debugName:p,keyframes:K.map((k,i)=>{const a=H[k[2]||'s'],n=K[i+1],b=H[(n&&n[2])||'s'];return{id:p+i,position:k[0],value:k[1],connectedRight:true,type:'bezier',handles:[a[2],a[3],b[0],b[1]]}})}}}
const st={sheetsById:{Main:{staticOverrides:{byObject:{}},sequence:{type:'PositionalSequence',length:len,subUnitsPerUnit:30,tracksByObject:tr}}},definitionVersion:'0.4.0',revisionHistory:['a']}
const pr=getProject('ostrov-day12',{state:st}), sh=pr.sheet('Main'), raf=createRafDriver({name:'r'}); await pr.ready
const V={}; for(const o in T){const ob=sh.object(o,Object.fromEntries(Object.keys(T[o]).map(p=>[p,types.number(T[o][p][0][1])])));V[o]=ob}
const out={}; for(const o in T)out[o]=[]; const N=Math.round(END*FPS)+2
for(let f=0;f<N;f++){sh.sequence.position=f/FPS; for(const o in T)out[o].push({...V[o].value})}
fs.writeFileSync('tracks.json',JSON.stringify(out)); console.log(N,out.Cam[0],out.Cam[Math.round((S[2]+1)*FPS)]); process.exit(0)
