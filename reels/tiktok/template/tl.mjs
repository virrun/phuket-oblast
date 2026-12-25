import pkg from '@theatre/core'; import {execSync} from 'child_process'; import fs from 'fs'; const {getProject,createRafDriver,types}=pkg
const [S,END]=JSON.parse(execSync('python3 film.py times')+''), FPS=30, len=Math.ceil(END)+1
// [время, значение, тип]: s плавно, o резкий вылет с мягкой посадкой, i разгон
const H={s:[.45,0,.55,1],o:[.12,.6,.2,1],i:[.6,0,.9,.6]}
const L=Math.log, T={Cam:{
 x:[[0,350],[S[1]-.25,350],[S[1]+.3,430,'s'],[S[2]-.2,440],[S[2]+.5,505,'s'],[S[3]-.2,505],[S[3]+.4,508,'s'],[S[4]-.1,508],[S[4]+.6,757,'s'],[S[5]-.3,757],[S[5]+.35,430,'s'],[END,430]],
 y:[[0,1130],[S[1]-.25,1130],[S[1]+.3,1160,'s'],[S[2]-.2,1160],[S[2]+.5,1120,'s'],[S[3]-.2,1120],[S[3]+.4,1000,'s'],[S[4]-.1,1000],[S[4]+.6,1010,'s'],[S[5]-.3,1010],[S[5]+.35,1160,'s'],[END,1160]],
 z:[[0,L(1.95)],[S[1]-.25,L(1.7),'s'],[S[1]+.3,L(2.5),'s'],[S[2]-.2,L(2.6),'s'],[S[2]+.5,L(1.5),'s'],[S[3]-.2,L(1.55),'s'],[S[3]+.4,L(1),'s'],[S[4]-.1,L(1)],[S[4]+.6,L(1.62),'s'],[S[5]-.3,L(1.66),'s'],[S[5]+.35,L(2.5),'s'],[S[6],L(2.6),'s'],[S[6]+.7,L(1.95),'s'],[END,L(2.05),'s']]},
 Crab:{x:[[0,345],[.2,345],[1.55,560,'s'],[S[1]-.35,560],[S[1]+.1,455,'o'],[S[2],455],[S[2]+.8,590,'s'],[S[5]-.5,590],[S[5]-.1,470,'o'],[S[5]+1.1,450,'s'],[END,450]],
  y:[[0,-40],[.2,-40],[.85,-330,'o'],[1.55,0,'i'],[1.75,-45,'o'],[1.95,0,'i'],[END,0]], r:[[0,0],[.2,0],[1.55,12.566,'s'],[END,12.566]]},
 Walk:{a:[[0,0],[S[4]-.2,0],[S[4]+1.7,1,'s'],[END,1]],b:[[0,0],[S[4]+.5,0],[S[4]+2.9,1,'s'],[END,1]]},
 Boat:{x:[[0,1300],[S[3]+.9,1300],[S[4]+.1,830,'o'],[S[4]+1.4,830],[S[4]+2.8,1400,'i'],[END,1400]]}}
const tr={}; for(const o in T){tr[o]={trackIdByPropPath:{},trackData:{}}; for(const p in T[o]){const K=T[o][p]; tr[o].trackIdByPropPath[JSON.stringify([p])]=p
 tr[o].trackData[p]={type:'BasicKeyframedTrack',__debugName:p,keyframes:K.map((k,i)=>{const a=H[k[2]||'s'],n=K[i+1],b=H[(n&&n[2])||'s'];return{id:p+i,position:k[0],value:k[1],connectedRight:true,type:'bezier',handles:[a[2],a[3],b[0],b[1]]}})}}}
const st={sheetsById:{Main:{staticOverrides:{byObject:{}},sequence:{type:'PositionalSequence',length:len,subUnitsPerUnit:30,tracksByObject:tr}}},definitionVersion:'0.4.0',revisionHistory:['a']}
const pr=getProject('ostrov-day4',{state:st}), sh=pr.sheet('Main'), raf=createRafDriver({name:'r'}); await pr.ready
const V={}; for(const o in T){const ob=sh.object(o,Object.fromEntries(Object.keys(T[o]).map(p=>[p,types.number(T[o][p][0][1])])));V[o]=ob}
const out={}; for(const o in T)out[o]=[]; const N=Math.round(END*FPS)+2
for(let f=0;f<N;f++){sh.sequence.position=f/FPS; for(const o in T)out[o].push({...V[o].value})}
fs.writeFileSync('tracks.json',JSON.stringify(out)); console.log(N,out.Cam[0],out.Cam[Math.round((S[2]+1)*FPS)]); process.exit(0)
