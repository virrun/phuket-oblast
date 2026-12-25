import cairocffi as C, math, random, subprocess, sys, json
W,H=1080,1920; FPS=30; CX=508
dur=lambda p: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
D=[dur(f's{i}.wav') for i in range(1,8)]; GAP=[.3,.35,.6,.5,.4,.3,0]
S=[];t=.15
for d,g in zip(D,GAP): S.append(t); t+=d+g
END=t+1.3
def hx(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
cl=lambda x,a=0,b=1:max(a,min(b,x))
io=lambda x:(lambda x:x*x*(3-2*x))(cl(x))
def back(x):
    x=cl(x); return 0 if x<=0 else 1+2.7*(x-1)**3+1.7*(x-1)**2
mix=lambda a,b,k:a+(b-a)*k
def fill(c,h,a=1): c.set_source_rgba(*hx(h),a); c.fill()
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def ell(c,x,y,a,b,h,al=1): c.save(); c.translate(x,y); c.scale(a,b); c.new_path(); c.arc(0,0,1,0,6.2832); c.restore(); fill(c,h,al)
def font(c,s,f='Inter Black'): c.select_font_face(f,0,1 if f=='Inter' else 0); c.set_font_size(s)
def tw(c,s): return c.text_extents(s)[4]
def text(c,s,x,y,size,col,al='c',f='Inter Black'):
    font(c,size,f); c.new_path(); c.move_to(x-tw(c,s)/2 if al=='c' else x,y); c.text_path(s); fill(c,col)
def pill(c,s,y,bg='#ffd60a',fg='#111111',k=1,size=50,x=CX):
    if k<=0: return
    c.save(); c.translate(x,y); c.scale(k,k); font(c,size); w=tw(c,s)+68; h=size*1.86; rr(c,-w/2,-h/2,w,h,22); fill(c,bg); text(c,s,0,size*.36,size,fg); c.restore()
def title(c,a,b,t0,t,t1=99,yel=True):
    k=back((t-t0)/.3); al=1-cl((t-t1)/.15)
    if k<=0 or al<=0: return
    c.save(); c.translate(CX,330); c.scale(k,k); c.push_group()
    for s,y,col in ((a,0,'#ffffff'),(b,92,'#ffd60a' if yel else '#ffffff')):
        sz=88; font(c,sz)
        while tw(c,s)>880: sz-=2; font(c,sz)
        for o,al2 in ((10,.18),(7,.35)): c.save(); c.translate(0,o); c.move_to(-tw(c,s)/2,y); c.text_path(s); c.set_line_width(o*1.6); c.set_line_join(1); c.set_source_rgba(0,0,0,al2); c.stroke(); c.restore()
        text(c,s,0,y+6,sz,'#000000'); text(c,s,0,y,sz,col)
    c.pop_group_to_source(); c.paint_with_alpha(al); c.restore()
SH=["#ff5d73","#ffb703","#2f86eb","#8338ec","#16b08a","#ff7b00","#ef476f","#118ab2"]; SK=["#f6d1b1","#e9b48f","#c98e68","#f1c7a5"]
def person(c,x,y,k,i,t,name=None,walk=False,wave=False):
    b=abs(math.sin(t*7+i*1.7))*(7 if walk or wave else 2.5); c.save(); c.translate(x,y); c.scale(k,k)
    ell(c,0,2,16,5,'#000000',.18); c.translate(0,-b); rr(c,-11,-38,22,36,9); fill(c,SH[i%8])
    if wave: c.set_line_cap(1); c.set_line_width(7); c.set_source_rgb(*hx(SK[i%4])); c.move_to(10,-32); c.line_to(20,-52+5*math.sin(t*12)); c.stroke()
    ell(c,0,-50,12,12,SK[i%4]); c.new_path(); c.move_to(-12,-52); c.curve_to(-6,-66,6,-66,12,-52); c.curve_to(4,-58,-4,-58,-12,-52); fill(c,'#3b2a20'); c.restore()
    if name: tag(c,x,y-86*k-b*k,name,26)
def tag(c,x,y,s,size,bg='#ffffff',fg='#222222',k=1):
    c.save(); c.translate(x,y); c.scale(k,k); font(c,size,'Inter ExtraBold'); w=tw(c,s)+30; h=size*1.7; rr(c,-w/2,-h/2,w,h,h/2); fill(c,bg); c.new_path(); c.move_to(-10,h/2-1); c.line_to(0,h/2+12); c.line_to(10,h/2-1); fill(c,bg); text(c,s,0,size*.36,size,fg,f='Inter ExtraBold'); c.restore()
def palm(c,x,y,k,lean,t,ghost=False,al=1):
    if k<=0: return
    c.save(); c.translate(x,y); c.scale(k,k); lean+=1.5*math.sin(t*1.4+x); L='#ffffff' if ghost else '#2f9e44'; T='#ffffff' if ghost else '#a0703f'
    c.push_group(); c.new_path(); c.move_to(-6,0); c.curve_to(lean*.6,-50,lean,-90,lean*1.6,-150); c.line_to(lean*1.6+10,-150); c.curve_to(lean+9,-90,lean*.6+9,-50,6,0); fill(c,T); tx,ty=lean*1.6+5,-150
    for a in (-160,-120,-60,-20,-90,200):
        r=math.radians(a); ex,ey=tx+85*math.cos(r),ty+85*math.sin(r)+25; cx,cy=tx+45*math.cos(r),ty+45*math.sin(r)-25
        c.new_path(); c.move_to(tx,ty); c.curve_to(cx,cy,cx,cy,ex,ey); c.curve_to(cx,cy+20,cx,cy+20,tx,ty); fill(c,L)
    if not ghost: ell(c,tx-6,ty+8,7,7,'#7a4b22'); ell(c,tx+7,ty+10,7,7,'#7a4b22')
    c.pop_group_to_source(); c.paint_with_alpha(.75*al if ghost else 1); c.restore()
NOLAB=[False]
def house(c,x,base,k,n,occ,hot=None,hk=0,t=0):
    fw,fh=210,57; c.save(); c.translate(x,base); c.scale(k,k); c.rectangle(-fw/2-10,0,fw+20,11); fill(c,'#adb5bd')
    for f in range(5):
        y=-(f+1)*fh; c.rectangle(-fw/2,y,fw,fh); fill(c,'#fff8ee')
        for i in range(4):
            q=f*4+i; X=-fw/2+16+i*48.5; on=q<occ; rr(c,X,y+12,33,31,4); fill(c,'#ffe08a' if on else '#6db5f8')
            if on: rr(c,X+9,y+28,15,15,5); fill(c,SH[(q*3+n)%8]); ell(c,X+16.5,y+24,6.5,6.5,SK[(q+n)%4])
            if hot==q and hk>0: rr(c,X-3,y+9,39,37,6); c.set_source_rgba(1,.18,.33,hk*(.65+.35*math.sin(t*9))); c.set_line_width(5); c.stroke()
        c.rectangle(-fw/2-11,y+fh-8,fw+22,8); fill(c,'#c9a27a')
    c.rectangle(-fw/2-11,-5*fh-6,fw+22,8); fill(c,'#c9a27a')
    if NOLAB[0]: c.restore(); return
    s=f'ДОМ №{n} · {occ}/20'; font(c,22,'Inter ExtraBold'); w=tw(c,s)+40; rr(c,-w/2,-5*fh-58,w,40,20); fill(c,'#1f9254' if occ==20 else '#2b3440'); text(c,s,0,-5*fh-30,22,'#ffffff',f='Inter ExtraBold'); c.restore()
def villa(c,x,y,k,p):
    c.save(); c.translate(x,y); c.scale(k,k); g=1-io((p-.75)/.25)
    if g>0:
        c.set_dash([10,8]); c.set_line_width(4); c.set_source_rgba(1,1,1,.95*g); rr(c,-70,-60,140,60,6); c.stroke(); c.move_to(-85,-60); c.line_to(0,-105); c.line_to(85,-60); c.close_path(); c.stroke(); c.set_dash([])
        if p<=0: text(c,'вилла?',0,-20,24,'#ffffff',f='Inter ExtraBold')
    if p>0:
        q=io(p/.5); c.save(); c.rectangle(-72,-60*q,144,60*q+2); c.clip(); rr(c,-70,-60,140,60,6); fill(c,'#ffffff'); rr(c,-55,-45,30,25,3); fill(c,'#74c0fc'); rr(c,35,-45,24,25,3); fill(c,'#74c0fc'); c.rectangle(0,-40,22,40); fill(c,'#8d5a2b'); c.restore()
        r=cl((p-.5)/.25)
        if r>0: c.save(); c.translate(0,-(1-io(r))*170); c.new_path(); c.move_to(-85,-58); c.line_to(0,-107); c.line_to(85,-58); c.close_path(); fill(c,'#d9480f'); c.restore()
        r=back((p-.75)/.25)
        if r>0: c.save(); c.translate(-45,16); c.scale(r,r); rr(c,-37,-11,74,22,8); fill(c,'#ffffff'); rr(c,-33,-8,66,16,6); fill(c,'#4dd4f0'); c.restore()
    c.restore()
def star(c,x,y,k,col='#ffd60a'):
    # значок «избранное»
    c.save(); c.translate(x,y); c.scale(k,k); rr(c,-52,-52,104,104,28); fill(c,'#ffffff'); c.new_path(); c.move_to(-22,-32); c.line_to(22,-32); c.line_to(22,34); c.line_to(0,16); c.line_to(-22,34); c.close_path(); fill(c,'#ffb300'); c.restore()
def sky(c,t):
    g=C.LinearGradient(0,0,0,777); g.add_color_stop_rgb(0,*hx('#4aa8e8')); g.add_color_stop_rgb(1,*hx('#c3e6ff')); c.set_source(g); c.rectangle(-400,-400,W+800,1177); c.fill()
    g=C.RadialGradient(847,543,40,847,543,170); g.add_color_stop_rgba(0,1,.88,.45,.75); g.add_color_stop_rgba(1,1,.9,.5,0); c.set_source(g); c.arc(847,543,170,0,7); c.fill(); ell(c,847,543,70,70,'#ffe07a')
    for x,y,k in ((170+t*5,527,1.05),(690+t*4,490,.78)):
        for dx,dy,a,b in ((0,0,70,28),(45,-16,50,32),(-40,-8,40,25),(85,4,40,20)): ell(c,x+dx*k,y+dy*k,a*k,b*k,'#ffffff',.95)
    g=C.LinearGradient(0,777,0,H); g.add_color_stop_rgb(0,*hx('#1fb6d6')); g.add_color_stop_rgb(1,*hx('#0a5f95')); c.set_source(g); c.rectangle(-400,777,W+800,1600); c.fill()
    c.set_line_width(3); c.set_source_rgba(1,1,1,.2)
    for j in range(28):
        y=800+j*42; c.new_path()
        for x in range(-300,W+320,24): c.line_to(x,y+6*math.sin(x*.05+t*1.5+j))
        c.stroke()
SEAT=(-105+16+97+16,-57+30)   # квартира 43: 1 этаж, 3-е окно
H3=(757,1095,.95); AX,AY=H3[0]+SEAT[0]*.95,H3[1]
try: TR=json.load(open('tracks.json'))
except Exception: TR=None
def tr(o,p,t): L=TR[o]; f=cl(t*FPS,0,len(L)-1.001); i=int(f); return mix(L[i][p],L[i+1][p],f-i)
SL0=[(215,1165,.66,-5),(415,1150,.6,5),(600,1160,.62,-5),(690,1205,.72,6),(800,1165,.64,5)]
WK=[(205,1165,1),(585,1168,3),(612,1200,0),(445,1172,1),(660,1165,4)]
NK=json.load(open('nicks.json'))
def crab(c,x,y,k,t,r=0,ang=False):
    c.save(); c.translate(x,y); c.scale(k,k)
    if r==0: ell(c,0,2,34,6,'#000000',.2)
    c.translate(0,-18-2*abs(math.sin(t*11))); c.rotate(r)
    c.set_line_cap(1); c.set_source_rgb(*hx('#b92f22')); c.set_line_width(4.5)
    for s in (-1,1):
        for j in range(3): w=3*math.sin(t*16+j*2+s); c.move_to(s*20,6); c.line_to(s*(33+j*3),4+j*4+w); c.line_to(s*(37+j*2),17+w*.4); c.stroke()
        up=-30-6*math.sin(t*(13 if ang else 5)+s); c.set_line_width(6); c.move_to(s*22,-4); c.line_to(s*38,-14); c.line_to(s*36,up+8); c.stroke(); c.set_line_width(4.5)
        o=.35+.3*abs(math.sin(t*(12 if ang else 4))); c.save(); c.translate(s*36,up); c.new_path(); c.move_to(0,0); c.arc(0,0,14,-math.pi/2+o,-math.pi/2-o+2*math.pi); c.close_path(); fill(c,'#e8432f'); c.restore(); c.set_source_rgb(*hx('#b92f22'))
    ell(c,0,0,29,18,'#e8432f'); ell(c,-8,-6,12,5,'#ff7a63',.8)
    for s in (-1,1):
        c.set_line_width(4); c.set_source_rgb(*hx('#b92f22')); c.move_to(s*9,-14); c.line_to(s*10,-25); c.stroke(); ell(c,s*10,-29,7.5,8,'#ffffff'); ell(c,s*10+1.5,-28,3.4,4,'#111111')
        if ang: c.set_line_width(3.5); c.set_source_rgb(0.1,0.05,0.05); c.move_to(s*18,-41); c.line_to(s*4,-35); c.stroke()
    c.set_line_width(3); c.set_source_rgb(*hx('#7a1a10')); c.new_path(); c.arc(0,3 if not ang else 11,7,.3,math.pi-.3) if not ang else c.arc(0,12,7,math.pi+.3,2*math.pi-.3); c.stroke(); c.restore()
def cap(c,x,y,k):  # фуражка губернатора
    c.save(); c.translate(x,y); c.scale(k,k); rr(c,-14,-70,28,10,4); fill(c,'#16325c'); ell(c,0,-71,17,7,'#ffffff'); rr(c,-13,-63,26,4,2); fill(c,'#ffd60a'); c.restore()
def couple(c,x,y,k,t,name=None,walk=False,wave=False):
    person(c,x+17*k,y,k,5,t+.4,None,walk,wave); person(c,x-15*k,y+3,k*1.06,2,t,None,walk,False); b=abs(math.sin(t*7+2*1.7))*(7 if walk else 2.5); cap(c,x-15*k,y+3-b*k*1.06,k*1.06)
    if name: tag(c,x,y-104*k,name,26)
def chute(c,x,y,k,a):
    c.save(); c.translate(x,y-150*k); c.rotate(a); c.scale(k,k); c.set_line_width(2.5); c.set_source_rgba(1,1,1,.9)
    for X in (-88,-45,0,45,88): c.move_to(X,-42); c.line_to(X*.12,104); c.stroke()
    for i,h in enumerate(('#ff2d55','#ffffff','#ff2d55','#ffffff','#ff2d55')):
        x0=-90+i*36; c.save(); c.new_path(); c.arc(0,-42,92,math.pi,0); c.close_path(); c.clip(); c.rectangle(x0-(3 if i==0 else 0),-140,38,100); fill(c,h); c.restore()
    c.restore()
def sign(c,x,y,k):
    if k<=0: return
    c.save(); c.translate(x,y); c.scale(k,k); c.rectangle(-3,-34,6,36); fill(c,'#8d5a2b'); rr(c,-46,-60,92,30,5); fill(c,'#ffd60a'); text(c,'НИЧЬЯ',0,-38,20,'#111111'); c.restore()
def boat(c,x,y,t):
    c.save(); c.translate(x,y+4*math.sin(t*3)); c.rotate(.02*math.sin(t*2.4)); ell(c,0,16,120,14,'#ffffff',.35)
    c.new_path(); c.move_to(-104,-22); c.line_to(104,-22); c.curve_to(94,16,70,20,50,20); c.line_to(-60,20); c.curve_to(-84,18,-98,0,-104,-22); fill(c,'#ffffff'); c.rectangle(-101,-14,200,9); fill(c,'#ff5d73')
    c.rectangle(-52,-140,7,120); fill(c,'#8d5a2b'); c.new_path(); c.move_to(-58,-136); c.line_to(-58,-34); c.line_to(-112,-34); c.close_path(); fill(c,'#ffd60a'); c.new_path(); c.move_to(-42,-136); c.line_to(-42,-88); c.line_to(-6,-112); c.close_path(); fill(c,'#ff2d55'); c.restore()
def bubble(c,x,y,nick,msg,k,col,laugh=False):
    if k<=0: return
    font(c,40,'Inter ExtraBold'); w1=230 if laugh else tw(c,msg); font(c,27,'Inter'); w=max(w1,tw(c,nick))+150; h=124
    c.save(); c.translate(x,y); c.scale(k,k); rr(c,-w/2,-h/2+7,w,h,32); fill(c,'#000000',.22); rr(c,-w/2,-h/2,w,h,32); fill(c,'#ffffff'); ell(c,-w/2+60,0,38,38,col); text(c,nick.lstrip('@')[0].upper(),-w/2+60,14,38,'#ffffff'); text(c,nick,-w/2+114,-14,27,'#777777','l','Inter')
    if laugh:
        for i in range(3):
            X=-w/2+136+i*56; ell(c,X,24,23,23,'#ffcc33'); c.new_path(); c.arc(X,26,13,0,math.pi); c.close_path(); fill(c,'#7a3b10'); c.set_line_width(3.5); c.set_source_rgb(.35,.17,.05)
            for d in (-1,1): c.new_path(); c.arc(X+d*9,20,5,math.pi,0); c.stroke(); ell(c,X+d*21,29,5,7,'#4db8ff')
    else: text(c,msg,-w/2+114,36,40,'#111111','l','Inter ExtraBold')
    c.restore()
def shout(c,x,y,s,k,t):
    if k<=0: return
    c.save(); c.translate(x+3*math.sin(t*40),y); c.scale(k,k); font(c,58); w=tw(c,s)+80; h=120; n=26; c.new_path()
    for i in range(n*2):
        a=math.pi*i/n; q=1.0 if i%2 else 1.16; c.line_to(w/2*1.08*q*math.copysign(abs(math.cos(a))**.6,math.cos(a)),h/2*1.1*q*math.copysign(abs(math.sin(a))**.6,math.sin(a)))
    c.close_path(); fill(c,'#ffffff'); c.new_path(); c.move_to(-30,h/2); c.line_to(10,h/2+58); c.line_to(34,h/2); c.close_path(); fill(c,'#ffffff'); text(c,s,0,20,58,'#d62839'); c.restore()
VL=[(330,1222,.92),(680,1222,.92),(505,1256,.86)]
OW=[(238,1238,1),(425,1232,3),(455,1200,0)]
def suitcase(c,x,y,k):
    if k<=0: return
    c.save(); c.translate(x,y); c.scale(k,k); c.set_line_width(5); c.set_source_rgb(*hx('#5b3517')); rr(c,-9,-42,18,14,5); c.stroke(); rr(c,-24,-33,48,34,6); fill(c,'#a5662f'); c.rectangle(-15,-33,5,34); fill(c,'#5b3517'); c.rectangle(10,-33,5,34); fill(c,'#5b3517'); c.restore()
def frame(c,t):
    n=max(i for i in range(7) if i==0 or t>=S[i]-.12); u=t-S[n]; z=math.exp(tr('Cam','z',t)); fx,fy=tr('Cam','x',t),tr('Cam','y',t)
    up=cl((z-1)/.62); c.save(); c.translate(CX,1000+130*up); c.scale(z,z); c.translate(-fx,-fy); sky(c,t)
    ell(c,CX,1100,530,205,'#8be6ee',.45); ell(c,CX,1088,484,178,'#f3d9a4'); ell(c,CX,1055,410,128,'#57b76a')
    ta,tb=S[4]+1.5,S[4]+2.75; occ=3+(t>=ta)+(t>=tb); hot=3 if t<tb else 4; NOLAB[0]=z>1.35 and fx<700
    house(c,CX,1000,.96,1,20); house(c,255,1095,.95,2,20); house(c,*H3[:2],.95,3,occ,hot,cl((t-ta)/.2)*(1-io((t-S[5]+.3)/.3)),t)
    palm(c,62,1112,.92,10,t); palm(c,950,1112,.92,-14,t); O=[(1205,lambda: palm(c,505,1190,.95,6,t))]
    for i,(x,y,q,l) in enumerate(((215,1165,.8,-7),(800,1168,.78,7))):
        g=back((t-S[3]-.75-i*.75)/.5); O.append((y,lambda x=x,y=y,q=q,l=l,g=g:(ell(c,x+3,y+1,24,7,'#7a4b22',.55*min(1,g)) if g>0 else None,palm(c,x,y,q*g,l,t))))
    for i,(x,y,k) in enumerate(VL):
        p=1 if i==0 else cl((t-S[2]-.45-(i-1)*.45)/1.5); a=1 if i<2 else back((t-S[2]+.1)/.35)
        O.append((y,lambda x=x,y=y,k=k,p=p,a=a: villa(c,x,y,k*a,p) if a>0 else None))
    for i,(x,y,s) in enumerate(WK):
        if (i==4 and t>S[2]-.3) or i==2 or (S[4]<t<S[5] and i==1): continue
        O.append((y+1,lambda x=x,y=y,s=s: person(c,x+12*math.sin(t*.9+s),y,1.0,s,t)))
    # трое новых хозяев вилл
    for i,(x,y,s) in enumerate(OW):
        h=io((t-S[2])/.9); X=mix(x,(238,765,590)[i],h); Y=mix(y,(1240,1240,1276)[i],h)
        O.append((Y,lambda X=X,Y=Y,s=s: person(c,X,Y,1.0,s,t+s*.3,walk=0<h<1,wave=True)))
    cx,cy=tr('Crab','x',t),tr('Crab','y',t); r=tr('Crab','r',t); talk=(S[1]<t<S[1]+D[1]) or (S[5]<t<S[5]+D[5]); hide=S[2]+.9<t<S[5]-.55
    if not hide:
        j=2.5*math.sin(t*45)*talk; O.append((1268,lambda: crab(c,cx+j,1266+cy,.95*(1+.06*abs(math.sin(t*13))*talk),t,0 if t>1.56 else r,t<S[6])))
        if t>S[5]-.6: O.append((1267,lambda: suitcase(c,cx+66,1267,.85*back((t-S[5]+.35)/.35))))
    for key,sid,pid,T0,dst in (('a',2,0,ta,3),('b',6,1,tb,4)):
        w=tr('Walk',key,t)
        if t>S[3]+.9 and t<T0:
            bx=tr('Boat','x',t)
            if w<.02: px,py=bx+(34 if key=='a' else -14),1268+4*math.sin(t*3)
            else: px,py=mix(850,AX+30-pid*20,w),mix(1262,1113,w)-46*math.sin(math.pi*min(1,w*3))*(w<.34)
            O.append((1301 if w<.25 else py,lambda px=px,py=py,sid=sid,w=w: person(c,px,py,1.12,sid,t,None,walk=w>.02,wave=w<.02)))
    if S[3]+.9<t<S[4]+2.8: O.append((1300,lambda: boat(c,tr('Boat','x',t),1282,t)))
    for y,f in sorted(O,key=lambda o:o[0]): f()
    c.restore()
    g=C.LinearGradient(0,0,0,560); g.add_color_stop_rgba(0,0,0,0,.5); g.add_color_stop_rgba(1,0,0,0,0); c.set_source(g); c.rectangle(0,0,W,560); c.fill()
    g=C.LinearGradient(0,1300,0,H); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,.75); c.set_source(g); c.rectangle(0,1300,W,620); c.fill()
    rr(c,58,165,200,68,14); fill(c,'#ff2d55'); text(c,'ДЕНЬ 4',158,214,40,'#ffffff'); bump=lambda t0:1+.12*math.sin(cl((t-t0)/.35)*math.pi)
    if n==0: title(c,'КРАБА','ВЫГНАЛИ!',-1,t); pill(c,f'В избранном: {int(cl((u-.7)/1.0)*3+.01)}',1440,k=bump(S[0]+1.7))
    elif n==1: title(c,'КРАБ','ПРОТИВ',S[1]-.1,t); shout(c,CX,800,'ЭТО МОЯ ВИЛЛА!',back((u-.55)/.25),t)
    elif n==2: title(c,'3 ИЗБРАННЫХ','= 3 ВИЛЛЫ',S[2]-.1,t); v=1+(u>1.9)+(u>2.35); pill(c,f'Вилл: {v}',1440,k=bump(S[2]+(1.9 if u<2.35 else 2.35)))
    elif n==3:
        title(c,'2 КОММЕНТАРИЯ','= 2 ПАЛЬМЫ',S[3]-.1,t)
        bubble(c,350,560,'@lifeaflip','Пальму!',back((u-.1)/.3),'#e5484d'); bubble(c,650,690,'@vantablack.vibe','',back((u-.8)/.3),'#3a4a6b',True)
        v=1+(u>1.0)+(u>1.75); pill(c,f'Пальм посажено: {v}',1380,'#30d158',k=bump(S[3]+(1.0 if u<1.75 else 1.75)))
    elif n==4:
        title(c,'НОВЫЕ ЖИТЕЛИ','НАС УЖЕ 45',S[4]-.1,t); q=back((u-.6)/.4)
        if q>0:
            c.save(); c.translate(CX,590); c.scale(q,q); rr(c,-420,-125,840,262,28); fill(c,'#000000',.3); rr(c,-420,-135,840,262,28); fill(c,'#fffaf0'); rr(c,-418,-133,836,258,26); c.set_source_rgb(*hx('#f2b705')); c.set_line_width(5); c.stroke()
            text(c,'ПХУКЕТСКАЯ ОБЛАСТЬ · ДОМ №3',-382,-84,25,'#0b4f8a','l','Inter ExtraBold')
            for i in range(2):
                sz=44; font(c,sz)
                while tw(c,NK[i])>440: sz-=2; font(c,sz)
                text(c,NK[i],-382,-22+i*62,sz,'#111111','l'); text(c,f'кв. {44+i}',128,-22+i*62,36,'#444444',f='Inter ExtraBold')
            text(c,'дата заселения: 25.12.2026',-382,92,24,'#888888','l','Inter'); s=cl((u-2.8)/.18)
            if s>0: c.translate(318,14); c.rotate(-.28); j=mix(2.2,1,s); c.scale(j,j); c.set_source_rgba(*hx('#d62839'),.92*s); c.set_line_width(7); c.new_path(); c.arc(0,0,76,0,7); c.stroke(); text(c,'ПРОПИСАНЫ',0,2,18,'#d62839'); text(c,'Дом №3',0,28,18,'#d62839')
            c.restore()
        pill(c,f'Жителей: {occ+40} / 60',1380,k=bump(ta if t<tb else tb))
    elif n==5: title(c,'КРАБ','ОБИДЕЛСЯ',S[5]-.1,t); shout(c,CX,800,'А МНЕ КУДА?!',back((u-1.0)/.25),t)
    else:
        title(c,'КРАБА ОСТАВИТЬ','ИЛИ ВЫСЕЛИТЬ?',S[6]-.1,t); pill(c,'ПИШИ В КОММЕНТЫ',1440,'#30d158',k=back((u-.3)/.35)*(1+.035*math.sin(t*8)),size=54)
        text(c,'1 комментарий = 1 пальма',CX,1552,38,'#ffffff',f='Inter ExtraBold'); text(c,'Квартира №46 свободна',CX,1606,34,'#ffd60a',f='Inter ExtraBold')
def surf(): return C.ImageSurface(C.FORMAT_ARGB32,W,H)
def render(a,b,out):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    s=surf(); c=C.Context(s)
    for f in range(a,b): c.identity_matrix(); frame(c,f/FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close(); p.wait()
if __name__=='__main__':
    m=sys.argv[1]
    if m=='times': print(json.dumps([S,END]))
    elif m=='still':
        for i,x in enumerate(sys.argv[2:]):
            n,d=x.split('+'); s=surf(); frame(C.Context(s),S[int(n)]+float(d)); s.write_to_png(f'f{i:02d}.png')
    else: render(int(m),int(sys.argv[2]),sys.argv[3])
