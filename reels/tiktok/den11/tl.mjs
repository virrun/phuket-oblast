import pkg from '@theatre/core'; import {execSync} from 'child_process'; import fs from 'fs'; const {getProject,createRafDriver,types}=pkg
const [S,END]=JSON.parse(execSync('python3 film.py times')+''), FPS=30, len=Math.ceil(END)+1
// [время, значение, тип]: s плавно, o резкий вылет с мягкой посадкой, i разгон
const H={s:[.45,0,.55,1],o:[.12,.6,.2,1],i:[.6,0,.9,.6]}
const L=Math.log, MISS=S[1]+1.3, THR=S[4]+.45, FIX=S[5]+.15, T={Cam:{
 x:[[0,752],[S[1]+.3,748],[S[1]+1.9,672,'s'],[S[2]-.4,660,'s'],[S[2]+.4,645,'s'],[S[3]-.15,650],[S[3]+.35,690,'s'],[S[4]-.1,685],[S[4]+.5,655,'s'],[S[5]-.5,640,'s'],[S[5]+.1,300,'s'],[S[5]+1.35,304,'s'],[S[5]+2.1,508,'s'],[S[6]-.25,508],[S[6]+.45,835,'s'],[S[6]+2.5,840,'s'],[S[6]+3.3,508,'s'],[END,508]],
 y:[[0,1165],[S[1]+.3,1168],[S[1]+1.9,1230,'s'],[S[2]-.2,1232],[S[3]-.15,1228],[S[3]+.35,1215,'s'],[S[4]-.1,1215],[S[4]+.5,1228,'s'],[S[5]-.5,1228],[S[5]+.1,1265,'s'],[S[5]+1.35,1262],[S[5]+2.1,1000,'s'],[S[6]-.25,1000],[S[6]+.45,815,'s'],[S[6]+2.5,820],[S[6]+3.3,1000,'s'],[END,1000]],
 z:[[0,L(2.05)],[S[1]+.3,L(2.2),'s'],[S[1]+1.9,L(2.05),'s'],[S[2]-.2,L(2.1)],[S[3]-.15,L(2.3),'s'],[S[3]+.35,L(2.45),'s'],[S[4]-.1,L(2.4)],[S[4]+.5,L(2.15),'s'],[S[5]-.5,L(2.3),'s'],[S[5]+.1,L(2.3),'s'],[S[5]+1.35,L(2.45),'s'],[S[5]+2.1,L(1),'s'],[S[6]-.25,L(1)],[S[6]+.45,L(2.1),'s'],[S[6]+2.5,L(2.25),'s'],[S[6]+3.3,L(1),'s'],[END,L(1.03),'s']]},
 Crab:{x:[[0,740],[MISS-.35,740],[MISS+.1,722,'o'],[S[5]-.5,722],[S[5]+.05,332,'s'],[END,332]],
  y:[[0,1259],[S[1]+.25,1259],[S[1]+.35,1250,'o'],[S[1]+.5,1259,'i'],[S[3]-.02,1259],[S[3]+.14,1222,'o'],[S[3]+.32,1259,'i'],[S[5]-.5,1259],[S[5]-.22,1120,'o'],[S[5]+.05,1252,'i'],[END,1252]]},
 Mer:{x:[[0,575],[S[5]+.6,575],[S[5]+2.2,500,'s'],[END,500]],r:[[0,130],[S[2]-.32,130],[S[2]+.1,-12,'o'],[S[2]+.38,0,'s'],[END,0]]},
 Roof:{x:[[0,631],[THR,631],[THR+.55,700,'s'],[S[5]-.5,700],[S[5]+.02,325,'s'],[FIX,249,'i'],[END,249]],
  y:[[0,1244],[THR,1244],[THR+.28,1120,'o'],[THR+.55,1168,'i'],[S[5]-.5,1168],[S[5]-.22,1030,'o'],[S[5]+.02,1165,'i'],[FIX,1268,'i'],[END,1268]],
  r:[[0,0],[THR,0],[THR+.55,6.283,'s'],[S[5]-.5,6.283],[FIX,12.566,'s'],[END,12.566]]},
 Ship:{x:[[0,1230],[S[6]-.3,1230],[S[6]+1.3,975,'o'],[END,958,'s']],y:[[0,800],[END,806]],s:[[0,.75],[S[6]-.3,.75],[END,.95]]}}
const tr={}; for(const o in T){tr[o]={trackIdByPropPath:{},trackData:{}}; for(const p in T[o]){const K=T[o][p]; tr[o].trackIdByPropPath[JSON.stringify([p])]=p
 tr[o].trackData[p]={type:'BasicKeyframedTrack',__debugName:p,keyframes:K.map((k,i)=>{const a=H[k[2]||'s'],n=K[i+1],b=H[(n&&n[2])||'s'];return{id:p+i,position:k[0],value:k[1],connectedRight:true,type:'bezier',handles:[a[2],a[3],b[0],b[1]]}})}}}
const st={sheetsById:{Main:{staticOverrides:{byObject:{}},sequence:{type:'PositionalSequence',length:len,subUnitsPerUnit:30,tracksByObject:tr}}},definitionVersion:'0.4.0',revisionHistory:['a']}
const pr=getProject('ostrov-day11',{state:st}), sh=pr.sheet('Main'), raf=createRafDriver({name:'r'}); await pr.ready
const V={}; for(const o in T){const ob=sh.object(o,Object.fromEntries(Object.keys(T[o]).map(p=>[p,types.number(T[o][p][0][1])])));V[o]=ob}
const out={}; for(const o in T)out[o]=[]; const N=Math.round(END*FPS)+2
for(let f=0;f<N;f++){sh.sequence.position=f/FPS; for(const o in T)out[o].push({...V[o].value})}
fs.writeFileSync('tracks.json',JSON.stringify(out)); console.log(N,out.Cam[0],out.Cam[Math.round((S[2]+1)*FPS)]); process.exit(0)
