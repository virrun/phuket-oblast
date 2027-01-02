import cairocffi as C, math, random, subprocess, sys, json
W,H=1080,1920; FPS=30; CX=508
dur=lambda p: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
D=[dur(f's{i}.wav') for i in range(1,9)]; GAP=[.2,.25,.25,.3,.3,.25,.3,0]
S=[];t=.15
for d,g in zip(D,GAP): S.append(t); t+=d+g
END=t+1.6
def hx(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
cl=lambda x,a=0,b=1:max(a,min(b,x))
io=lambda x:(lambda x:x*x*(3-2*x))(cl(x))
def back(x):
    x=cl(x); return 0 if x<=.01 else 1+2.7*(x-1)**3+1.7*(x-1)**2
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
    if k<=.01: return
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
    if k<=.01: return
    c.save(); c.translate(x,y); c.scale(k,k); font(c,size,'Inter ExtraBold'); w=tw(c,s)+30; h=size*1.7; rr(c,-w/2,-h/2,w,h,h/2); fill(c,bg); c.new_path(); c.move_to(-10,h/2-1); c.line_to(0,h/2+12); c.line_to(10,h/2-1); fill(c,bg); text(c,s,0,size*.36,size,fg,f='Inter ExtraBold'); c.restore()
def palm(c,x,y,k,lean,t,ghost=False,al=1,leaf=None):
    if k<=.01: return
    c.save(); c.translate(x,y); c.scale(k,k); lean+=1.5*math.sin(t*1.4+x); L='#ffffff' if ghost else leaf or '#2f9e44'; T='#ffffff' if ghost else '#a0703f'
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
    if k<=.01: return
    c.save(); c.translate(x,y); c.scale(k,k); c.rectangle(-3,-34,6,36); fill(c,'#8d5a2b'); rr(c,-46,-60,92,30,5); fill(c,'#ffd60a'); text(c,'НИЧЬЯ',0,-38,20,'#111111'); c.restore()
def boat(c,x,y,t):
    c.save(); c.translate(x,y+4*math.sin(t*3)); c.rotate(.02*math.sin(t*2.4)); ell(c,0,16,120,14,'#ffffff',.35)
    c.new_path(); c.move_to(-104,-22); c.line_to(104,-22); c.curve_to(94,16,70,20,50,20); c.line_to(-60,20); c.curve_to(-84,18,-98,0,-104,-22); fill(c,'#ffffff'); c.rectangle(-101,-14,200,9); fill(c,'#ff5d73')
    c.rectangle(-52,-140,7,120); fill(c,'#8d5a2b'); c.new_path(); c.move_to(-58,-136); c.line_to(-58,-34); c.line_to(-112,-34); c.close_path(); fill(c,'#ffd60a'); c.new_path(); c.move_to(-42,-136); c.line_to(-42,-88); c.line_to(-6,-112); c.close_path(); fill(c,'#ff2d55'); c.restore()
def bubble(c,x,y,nick,msg,k,col,laugh=False):
    if k<=.01: return
    font(c,40,'Inter ExtraBold'); w1=230 if laugh else tw(c,msg); font(c,27,'Inter'); w=max(w1,tw(c,nick))+150; h=124
    c.save(); c.translate(x,y); c.scale(k,k); rr(c,-w/2,-h/2+7,w,h,32); fill(c,'#000000',.22); rr(c,-w/2,-h/2,w,h,32); fill(c,'#ffffff'); ell(c,-w/2+60,0,38,38,col); text(c,nick.lstrip('@')[0].upper(),-w/2+60,14,38,'#ffffff'); text(c,nick,-w/2+114,-14,27,'#777777','l','Inter')
    if laugh:
        for i in range(3):
            X=-w/2+136+i*56; ell(c,X,24,23,23,'#ffcc33'); c.new_path(); c.arc(X,26,13,0,math.pi); c.close_path(); fill(c,'#7a3b10'); c.set_line_width(3.5); c.set_source_rgb(.35,.17,.05)
            for d in (-1,1): c.new_path(); c.arc(X+d*9,20,5,math.pi,0); c.stroke(); ell(c,X+d*21,29,5,7,'#4db8ff')
    else: text(c,msg,-w/2+114,36,40,'#111111','l','Inter ExtraBold')
    c.restore()
def shout(c,x,y,s,k,t):
    if k<=.01: return
    c.save(); c.translate(x+3*math.sin(t*40),y); c.scale(k,k); font(c,58); w=tw(c,s)+80; h=120; n=26; c.new_path()
    for i in range(n*2):
        a=math.pi*i/n; q=1.0 if i%2 else 1.16; c.line_to(w/2*1.08*q*math.copysign(abs(math.cos(a))**.6,math.cos(a)),h/2*1.1*q*math.copysign(abs(math.sin(a))**.6,math.sin(a)))
    c.close_path(); fill(c,'#ffffff'); c.new_path(); c.move_to(-30,h/2); c.line_to(10,h/2+58); c.line_to(34,h/2); c.close_path(); fill(c,'#ffffff'); text(c,s,0,20,58,'#d62839'); c.restore()
VL=[(330,1222,.92),(680,1222,.92),(505,1256,.86)]
OW=[(238,1238,1),(425,1232,3),(455,1200,0)]
def suitcase(c,x,y,k):
    if k<=.01: return
    c.save(); c.translate(x,y); c.scale(k,k); c.set_line_width(5); c.set_source_rgb(*hx('#5b3517')); rr(c,-9,-42,18,14,5); c.stroke(); rr(c,-24,-33,48,34,6); fill(c,'#a5662f'); c.rectangle(-15,-33,5,34); fill(c,'#5b3517'); c.rectangle(10,-33,5,34); fill(c,'#5b3517'); c.restore()

# ---- День 11: русалка ----
def helmet(c,y=-38):
    c.new_path(); c.arc(0,y,19,math.pi,0); c.close_path(); fill(c,'#ffc61a'); rr(c,-4,y-22,8,20,3); fill(c,'#ffe07a'); rr(c,-25,y-3,50,6,3); fill(c,'#e6a800')
def hcrab(c,x,y,k,t,talk=False,look=0,ang=False,shock=False,hammer=None,walk=0):
    c.save(); c.translate(x,y); c.scale(k,k); (ell(c,0,2,34,6,'#000000',.18) if x>690 and y>1240 else None); b=2*abs(math.sin(t*(11 if talk else 4))); c.translate(0,-18-b); R='#b92f22'
    c.set_line_cap(1); c.set_source_rgb(*hx(R)); c.set_line_width(4.5)
    for s in (-1,1):
        for j in range(3): w=2.5*math.sin(t*(16 if walk else 5)+j*2+s); c.move_to(s*20,6); c.line_to(s*(33+j*3),4+j*4+w); c.line_to(s*(37+j*2),17+b+w*.2); c.stroke()
        up=-30-5*math.sin(t*(9 if talk else 3)+s)-(9 if shock else 0)
        if hammer is not None and s<0: up=-34+40*hammer
        c.set_line_width(6); c.move_to(s*22,-4); c.line_to(s*38,-14); c.line_to(s*36,up+8); c.stroke(); c.set_line_width(4.5)
        if hammer is not None and s<0:
            c.save(); c.translate(-38,up); c.rotate(.5-1.5*hammer); rr(c,-3,-36,6,38,2); fill(c,'#8d5a2b'); rr(c,-15,-46,30,14,3); fill(c,'#6c757d'); c.restore()
        o=.35+.25*abs(math.sin(t*(9 if talk else 3))); c.save(); c.translate(s*36,up); c.new_path(); c.move_to(0,0); c.arc(0,0,14,-math.pi/2+o,-math.pi/2-o+2*math.pi); c.close_path(); fill(c,'#e8432f'); c.restore(); c.set_source_rgb(*hx(R))
    ell(c,0,0,29,18,'#e8432f'); ell(c,-9,-7,12,4.5,'#ff7a63',.8)
    bl=(t%3.1)<.11
    for s in (-1,1):
        c.set_line_width(4); c.set_source_rgb(*hx(R)); c.move_to(s*9,-14); c.line_to(s*10,-25); c.stroke(); e=1.18 if shock else 1
        if bl and not shock: ell(c,s*10,-29,7.5,8,'#e8432f')
        else: ell(c,s*10,-29,7.5*e+1.3,8*e+1.3,'#7a1a10'); ell(c,s*10,-29,7.5*e,8*e,'#ffffff'); ell(c,s*10+look*3.2,-28+(1.5 if look<0 else 0),3.2,3.8,'#111111')
    if talk or shock: q=abs(math.sin(t*13)) if talk else .8; ell(c,0,7,6,2+5*q,'#5a100a')
    else: c.set_line_width(3); c.set_source_rgb(*hx('#7a1a10')); c.new_path(); c.arc(0,3,7,.3,math.pi-.3); c.stroke()
    helmet(c); c.restore()
def octo(c,x,y,k,t,look=-1):
    c.save(); c.translate(x,y); c.scale(k,k); ell(c,0,2,44,6,'#000000',.18); rr(c,-32,-34,64,36,6); fill(c,'#6b3d1a'); P='#8b5cf0'; Q='#5b34a8'; b=1.5*math.sin(t*2.6)
    c.translate(0,b)
    for s in (-1,1):
        for j in range(3):
            w=3*math.sin(t*2.4+j+s)
            for lw,col in ((12,Q),(8,P)):
                c.set_line_cap(1); c.set_line_width(lw); c.set_source_rgb(*hx(col)); c.new_path(); c.move_to(s*14,-34); c.curve_to(s*(30+j*7),-44+j*5,s*(38+j*7),-26,s*(34+j*8)+w,-5-b); c.stroke()
    c.new_path(); c.arc(0,-52,29,math.pi,0); c.curve_to(30,-28,18,-22,0,-22); c.curve_to(-18,-22,-30,-28,-29,-52); c.close_path(); c.set_source_rgb(*hx(Q)); c.set_line_width(4); c.stroke_preserve(); fill(c,P); ell(c,-12,-66,8,5,'#b79bff',.8)
    bl=(t%3.7)<.12
    for s in (-1,1):
        if bl: c.set_line_width(3); c.set_source_rgb(*hx(Q)); c.move_to(s*11-6,-48); c.line_to(s*11+6,-48); c.stroke()
        else: ell(c,s*11,-50,7.5,8.5,'#ffffff'); ell(c,s*11+look*3,-49,3.3,4.2,'#111111')
    c.set_line_width(2.6); c.set_source_rgb(*hx('#3b1f78')); c.new_path(); c.arc(0,-38,5.5,.35,math.pi-.35); c.stroke()
    c.new_path(); c.move_to(-27,-68); c.curve_to(-20,-100,10,-106,34,-84); c.curve_to(30,-80,26,-76,27,-68); c.close_path(); fill(c,'#e03131'); rr(c,-30,-74,60,11,5.5); fill(c,'#ffffff'); ell(c,35,-82,7.5,7.5,'#ffffff')
    c.translate(0,-b); rr(c,-32,-17,64,20,5); fill(c,'#a5662f'); c.rectangle(-20,-17,5,20); fill(c,'#5b3517'); c.rectangle(15,-17,5,20); fill(c,'#5b3517'); rr(c,-6,-17,12,8,2); fill(c,'#ffd60a')
    for s in (-1,1): ell(c,s*12,-17,7,5,P)
    c.restore()
CH=[(-22,4),(-14,-7),(-7,-3),(3,-15),(13,-8),(20,-13),(22,3),(9,6),(-4,3)]
def chunk(c,x,y,k,r=0,nails=False,hole=False):
    c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k); c.new_path()
    for p in CH: c.line_to(*p)
    c.close_path()
    if hole: fill(c,'#3a1a0c')
    else:
        c.set_line_join(1); c.set_line_width(2); c.set_source_rgb(*hx('#a63a0a')); c.stroke_preserve(); fill(c,'#f0702a')
        if nails:
            for p in ((-12,-1),(3,-8),(15,-3)): ell(c,*p,2.2,2.2,'#dee2e6')
    c.restore()
def coin(c,x,y,k,sp):
    c.save(); c.translate(x,y); c.scale(k,k); w=max(.12,abs(math.cos(sp))); c.scale(w,1); ell(c,0,0,17,17,'#b8860b'); ell(c,0,0,14.5,14.5,'#ffd43b'); text(c,'1' if math.cos(sp)>0 else '?',0,7,20,'#b8860b'); c.restore()
def splash(c,x,y,u,k=1):
    if not 0<u<.9: return
    for i in range(11):
        a=-math.pi/2+(i-5)*.23; v=(150+37*((i*7)%5))*k; X=x+math.cos(a)*v*u*1.1; Y=y+math.sin(a)*v*u*1.5+330*k*u*u
        if Y<y+6: ell(c,X,Y,5*k*(1-u*.6),6.5*k*(1-u*.6),'#dff6ff',.95)
    for j in (0,.16):
        q=u-j
        if q>0: c.save(); c.translate(x,y); c.scale(1,.28); c.new_path(); c.arc(0,0,95*k*q,0,7); c.restore(); c.set_line_width(4*(1-q)); c.set_source_rgba(1,1,1,.8*(1-q/.9)); c.stroke()
def mermaid(c,x,y,k,t,rise=0,talk=False,hold_coin=True,hold_roof=True,look=1,wave=False):
    # y = линия воды, rise: насколько ещё под водой
    if rise>118: return
    bob=2*math.sin(t*2.3); c.save(); c.translate(x,y); c.scale(k,k); ell(c,0,1,46,8,'#ffffff',.25)
    c.save(); c.rectangle(-110,-200,220,201); c.clip(); c.translate(0,rise+bob); S_='#f6c9a8'; HR='#ff7a2f'; HD='#e25f16'; TL='#1fa89a'
    sw=.12*math.sin(t*3); c.save(); c.translate(58,2); c.rotate(.25+sw); c.new_path(); c.move_to(-9,12); c.curve_to(-9,-6,-6,-16,-3,-22); c.line_to(4,-22); c.curve_to(8,-12,9,0,9,12); c.close_path(); fill(c,TL)
    c.new_path(); c.move_to(0,-18); c.curve_to(-10,-24,-24,-30,-25,-46); c.curve_to(-14,-44,-4,-38,0,-31); c.curve_to(4,-38,14,-44,25,-46); c.curve_to(24,-30,10,-24,0,-18); c.close_path(); fill(c,'#17897e'); c.restore()
    c.new_path(); c.move_to(-17,-62); c.curve_to(-28,-40,-22,-22,-27,-6); c.curve_to(-14,0,-8,-6,0,-6); c.curve_to(8,-6,14,0,26,-7); c.curve_to(21,-24,28,-42,17,-62); c.close_path(); fill(c,HD)
    c.set_line_cap(1); c.set_line_width(7.5); c.set_source_rgb(*hx(S_))
    ly=-64+2*math.sin(t*4) if hold_coin else -20; c.new_path(); c.move_to(-10,-34)
    if hold_coin: c.line_to(-27,-36); c.line_to(-34,ly)
    else: c.line_to(-20,-22); c.line_to(-14,-12)
    c.stroke(); up=hold_roof or wave; wv=6*math.sin(t*9) if wave and not hold_roof else 0; c.new_path(); c.move_to(10,-34)
    if up: c.line_to(27,-36); c.line_to(34+wv,-62)
    else: c.line_to(21,-22); c.line_to(13,-12)
    c.stroke(); c.new_path(); c.move_to(-12,-37); c.curve_to(-6,-41,6,-41,12,-37); c.curve_to(9,-24,9,-16,12,-4); c.line_to(12,30); c.line_to(-12,30); c.line_to(-12,-4); c.curve_to(-9,-16,-9,-24,-12,-37); fill(c,S_)
    c.rectangle(-12.5,-6,25,40); fill(c,TL); ell(c,0,-6,12.5,3.5,TL); ell(c,-5.5,-29,6.5,5.5,'#8b5cf0'); ell(c,5.5,-29,6.5,5.5,'#8b5cf0'); c.rectangle(-3,-45,6,8); fill(c,'#eab793')
    ell(c,0,-56,15.5,15.5,S_); bl=(t%2.9)<.11
    for s in (-1,1):
        if bl: c.set_line_width(2); c.set_source_rgb(.1,.1,.15); c.new_path(); c.arc(s*6,-56,3,.2,math.pi-.2); c.stroke()
        else: ell(c,s*6+look*1.3,-55,2.5,3.4,'#1c1f33'); ell(c,s*6+look*1.3+.9,-56.2,.9,1,'#ffffff')
        ell(c,s*9.5,-49.5,3,1.9,'#ff9a8a',.7)
    if talk: ell(c,look,-47,3.6,1.2+3.2*abs(math.sin(t*12)),'#a8324a')
    else: c.set_line_width(2); c.set_source_rgb(*hx('#a8324a')); c.new_path(); c.arc(look,-49.5,4,.3,math.pi-.3); c.stroke()
    c.new_path(); c.move_to(-17.5,-46); c.curve_to(-22,-78,22,-78,17.5,-46); c.curve_to(16,-56,12,-62,3,-66); c.curve_to(-4,-60,-14,-60,-17.5,-46); fill(c,HR)
    for a in range(5): ell(c,12+4.2*math.cos(a*1.257),-67+4.2*math.sin(a*1.257),3.2,3.2,'#ffffff')
    ell(c,12,-67,2.6,2.6,'#ffd60a')
    if hold_roof: chunk(c,37,-72,1.15,.12*math.sin(t*3))
    if hold_coin: coin(c,-36,ly-13,.9,0)
    c.restore()
    c.set_line_width(3); c.set_source_rgba(1,1,1,.75); c.save(); c.scale(1,.2); c.new_path(); c.arc(0,5,20+2*math.sin(t*3),.1,math.pi-.1); c.restore(); c.stroke(); c.restore()
def garland(c,x,y,k,lean,t):
    c.save(); c.translate(x,y); c.scale(k,k); lean+=1.5*math.sin(t*1.4+x); tx,ty=lean*1.6+5,-150; CL=['#ff3b5c','#ffd60a','#30d158','#4dabf7']; n=0
    for i in range(6): q=i/6; ell(c,lean*1.6*q**1.3+(6 if i%2 else -4),-150*q-6,4.5,4.5,CL[(n+int(t*2.5))%4]); n+=1
    for a in (-160,-120,-60,-20):
        r=math.radians(a); ex,ey=tx+85*math.cos(r),ty+85*math.sin(r)+25; cx,cy=tx+45*math.cos(r),ty+45*math.sin(r)-25
        for q in (.45,.72,1): X=(1-q)**2*tx+2*q*(1-q)*cx+q*q*ex; Y=(1-q)**2*ty+2*q*(1-q)*cy+q*q*ey; ell(c,X,Y+5,4.5,4.5,CL[(n+int(t*2.5))%4]); n+=1
    c.new_path()
    for i in range(10): a=-math.pi/2+i*math.pi/5; R=19 if i%2==0 else 8.5; c.line_to(tx+R*math.cos(a),ty-8+R*math.sin(a))
    c.close_path(); fill(c,'#ffd60a'); c.restore()
def pier(c):
    for X in (695,765,835,905,962): c.rectangle(X,1262,9,54); fill(c,'#6b4423'); ell(c,X+4.5,1316,12,3,'#ffffff',.3)
    for i in range(12): c.rectangle(687+i*24,1258,23,12); fill(c,'#a0703f' if i%2 else '#8d5f33')
    c.rectangle(687,1269,288,4); fill(c,'#5b3a1c')
def villa7(c,t,fixed):
    x,y=286,1338
    for X in (202,258,314,388): c.rectangle(X,y+6,9,54); fill(c,'#6b4423'); ell(c,X+4.5,y+60,12,3,'#ffffff',.3)
    for i in range(5): rr(c,378+i*9,y-2-i*13,50,8,2); fill(c,'#a0703f' if i%2 else '#8d5f33')
    c.rectangle(192,y,216,11); fill(c,'#8d5f33'); c.rectangle(192,y+10,216,4); fill(c,'#5b3a1c'); villa(c,x,y,1,1)
    chunk(c,x-37,y-70,1,0,hole=True)
    if fixed: chunk(c,x-37,y-70,1.06,0,nails=True)
def ship(c,x,y,k,t):
    c.save(); c.translate(x,y+2*math.sin(t*2)); c.rotate(.025*math.sin(t*1.7)); c.scale(k,k); ell(c,0,20,92,8,'#ffffff',.35)
    for X,h,w in ((-34,98,46),(18,128,62)):
        c.rectangle(X-3,-h-12,6,h); fill(c,'#5b3517'); c.new_path(); c.move_to(X-w/2,-h-4); c.line_to(X+w/2,-h-4); c.curve_to(X+w/2+13,-h*.62,X+w/2+10,-h*.45,X+w/2-2,-26); c.line_to(X-w/2-2,-26); c.curve_to(X-w/2+10,-h*.5,X-w/2+9,-h*.7,X-w/2,-h-4); fill(c,'#1c1f26')
    ell(c,24,-84,12,11,'#ffffff'); rr(c,18,-78,12,10,3); fill(c,'#ffffff'); ell(c,20,-84,3.2,3.6,'#1c1f26'); ell(c,28.5,-84,3.2,3.6,'#1c1f26')
    c.new_path(); c.move_to(18,-140); c.line_to(18,-158); c.line_to(44,-149); c.close_path(); fill(c,'#e03131')
    c.new_path(); c.move_to(-88,-30); c.line_to(-62,-14); c.line_to(62,-14); c.line_to(86,-28); c.curve_to(80,4,62,20,46,20); c.line_to(-52,20); c.curve_to(-72,16,-84,-4,-88,-30); fill(c,'#7a4b22'); c.rectangle(-68,-8,138,6); fill(c,'#ffd60a')
    for X in (-40,-10,20): ell(c,X,7,5,5,'#2b1a0c')
    c.restore()
# ---- День 12: пират ----
def sabre(c,x,y,k,r):
    c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k); c.new_path(); c.move_to(-3,-8); c.curve_to(-5,-34,-2,-52,10,-68); c.curve_to(9,-48,7,-30,4,-8); c.close_path(); c.set_source_rgb(*hx('#868e96')); c.set_line_width(2); c.stroke_preserve(); fill(c,'#e9ecef')
    rr(c,-10,-10,21,5,2.5); fill(c,'#ffd60a'); rr(c,-3,-7,6,15,2.5); fill(c,'#5b3517'); c.restore()
def pirate(c,x,y,k,t,talk=False,look=-1,arm=1.0,sab=True,cry=0,hug=0,air=False,mapk=0):
    # arm: 1 сабля поднята, 0 рука опущена; hug: обнимает то, что слева
    c.save(); c.translate(x,y); c.scale(k,k); S_='#e9b48f'; CO='#a61e2b'; CD='#7d1520'; BR='#2a1d18'
    if not air: ell(c,0,2,27,5,'#000000',.18)
    b=(0 if air else 1.6*abs(math.sin(t*(9 if cry>0 else 3)))); c.set_line_cap(1)
    c.rectangle(-13,-24,10,20); fill(c,'#343a40'); rr(c,-18,-8,16,9,4); fill(c,'#1c1f26'); c.rectangle(5,-24,6,24); fill(c,'#a0703f'); c.rectangle(4,-3,8,4); fill(c,'#5b3517')
    c.translate(0,-b); c.rotate(-.10*hug)
    def arm_(x0,y0,x1,y1,x2,y2):
        c.set_line_width(10); c.set_source_rgb(*hx(CD)); c.new_path(); c.move_to(x0,y0); c.line_to(x1,y1); c.line_to(x2,y2); c.stroke(); ell(c,x2,y2,5.5,5.5,S_)
    if hug<.5: arm_(18,-60,29,-46,26,-30)
    c.new_path(); c.move_to(-17,-66); c.line_to(17,-66); c.curve_to(21,-44,24,-26,26,-16); c.line_to(-26,-16); c.curve_to(-24,-26,-21,-44,-17,-66); fill(c,CO)
    c.new_path(); c.move_to(-6,-66); c.line_to(6,-66); c.line_to(8,-16); c.line_to(-8,-16); c.close_path(); fill(c,'#f8f9fa')
    for q in (-52,-42): c.rectangle(-7,q,14,3.5); fill(c,'#343a40')
    c.rectangle(-23,-34,46,7); fill(c,'#1c1f26'); rr(c,-6,-36,12,11,2); fill(c,'#ffd60a'); rr(c,-3,-33,6,5,1); fill(c,'#1c1f26')
    for s in (-1,1): ell(c,s*14,-65,8,4,'#ffd60a')
    ell(c,0,-83,17,17,S_); ell(c,16,-82,3.5,4.5,S_); ell(c,16.5,-75,2.6,2.6,'#ffd60a')
    c.new_path(); c.move_to(-17.5,-82); c.curve_to(-19,-62,-9,-52,0,-50); c.curve_to(9,-52,19,-62,17.5,-82); c.curve_to(12,-74,7,-77,look*2,-77); c.curve_to(-7,-77,-12,-74,-17.5,-82); fill(c,BR)
    e=look*6.5+0; p=-look*7.5
    ell(c,e,-86,5.6,6.2,'#ffffff'); wob=.6*math.sin(t*22)*cry; ell(c,e+look*1.6+wob,-85.4+.8*cry,2.7,3.2,'#111111')
    if cry>0: ell(c,e+look*.3,-83.6,4.8,2.2*cry,'#8fd6ff',.9)
    c.set_line_width(3.2); c.set_source_rgb(*hx(BR)); c.new_path(); c.move_to(e-5.5,-94+(3.5*cry if look>0 else -3.0*cry+1)); c.line_to(e+5.5,-94+(-3*cry+1 if look>0 else 3.5*cry-1)); c.stroke()
    ell(c,p,-86,6.2,6.4,'#1c1f26'); c.set_line_width(2); c.set_source_rgb(*hx('#1c1f26')); c.new_path(); c.move_to(-17,-92); c.line_to(17,-90); c.stroke()
    ell(c,look*2,-77.5,4,3,'#d99a75')
    if talk: ell(c,look*2,-69,5,1.5+3.6*abs(math.sin(t*12)),'#7a1a22')
    else:
        c.set_line_width(2.4); c.set_source_rgb(*hx('#c46a5a')); c.new_path()
        (c.arc(look*2,-65.5,4.5,math.pi+.3,2*math.pi-.3) if cry>0 and hug<.5 else c.arc(look*2,-71.5,4.5,.3,math.pi-.3)); c.stroke()
    c.new_path(); c.move_to(-31,-95); c.curve_to(-24,-101,-20,-121,0,-122); c.curve_to(20,-121,24,-101,31,-95); c.curve_to(14,-99,-14,-99,-31,-95); c.close_path(); c.set_line_join(1); c.set_line_width(3.5); c.set_source_rgb(*hx('#ffd60a')); c.stroke_preserve(); fill(c,'#1c1f26')
    ell(c,0,-110,6,5.5,'#ffffff'); rr(c,-3.3,-107,6.6,5.5,1.5); fill(c,'#ffffff'); ell(c,-2.3,-110,1.6,1.8,'#1c1f26'); ell(c,2.3,-110,1.6,1.8,'#1c1f26')
    if cry>0:
        for s_,X in ((0,e+look*3),(.5,e-look*2)):
            q=(t*1.5+s_)%1; ell(c,X+look*3*q,-81+34*q,2.6,3.6,'#6cc7ff',cry*(1-q**3))
    if hug>=.5:
        h=io((hug-.5)*2); arm_(12,-60,-12,-50,-30*h-6,-52); arm_(-15,-58,-24,-42,-30*h-8,-34)
    elif mapk>0: arm_(-18,-60,-30,-58,-31,-82)
    else:
        hx1,hy1=mix(-27,-32,arm),mix(-46,-62,arm); hx2,hy2=mix(-26,-36,arm),mix(-30,-84,arm)
        if sab: sabre(c,hx2,hy2,1.05,mix(-2.3,-.35+.08*math.sin(t*6),arm))
        arm_(-18,-60,hx1,hy1,hx2,hy2)
    c.restore()
def tubpalm(c,x,y,g,t):
    if g<=.02: return
    palm(c,x,y-24,.76*back(g),-14,t,leaf='#8ce04a'); k=back(g*1.6); c.save(); c.translate(x,y); c.scale(k,k); c.new_path(); c.move_to(-17,-30); c.curve_to(-22,-18,-22,-10,-16,0); c.line_to(16,0); c.curve_to(22,-10,22,-18,17,-30); c.close_path(); fill(c,'#a5662f'); ell(c,0,-30,17,4,'#4a2c14')
    for q in (-23,-8): c.rectangle(-20,q,40,4); fill(c,'#6c757d')
    c.restore()
def cross(c,x,y,k,t=0):
    if k<=.01: return
    c.save(); c.translate(x,y); c.scale(k,k*.8); c.set_line_cap(1)
    for lw,col in ((21,'#ffffff'),(13,'#e01e37')):
        c.set_line_width(lw); c.set_source_rgb(*hx(col)); c.new_path(); c.move_to(-22,-20); c.line_to(22,20); c.move_to(22,-20); c.line_to(-22,20); c.stroke()
    c.restore()
def tmap(c,x,y,k,t,u):
    if k<=.01: return
    c.save(); c.translate(x,y+5*math.sin(t*2)); c.rotate(-.035+.01*math.sin(t*1.6)); c.scale(k,k); rng=random.Random(5)
    def sheet(o):
        c.new_path(); P=[]
        for i in range(15): P.append((-310+i*620/14,-215+rng.uniform(-6,6)))
        for i in range(1,10): P.append((310+rng.uniform(-6,6),-215+i*43))
        for i in range(1,15): P.append((310-i*620/14,215+rng.uniform(-6,6)))
        for i in range(1,10): P.append((-310+rng.uniform(-6,6),215-i*43))
        for X,Y in P: c.line_to(X+o,Y+o)
        c.close_path()
    sheet(10); fill(c,'#000000',.25); rng.seed(5); sheet(0); c.set_line_width(7); c.set_source_rgb(*hx('#9c6b30')); c.stroke_preserve(); fill(c,'#f2d9a0')
    ell(c,-235,-150,42,24,'#dcb974',.6); ell(c,220,165,60,24,'#dcb974',.6); ell(c,20,10,215,140,'#d9b36a'); ell(c,20,6,196,122,'#c3c77a')
    def hs(X,Y,w,h,n):
        c.rectangle(X-w/2,Y-h,w,h); fill(c,'#fff3d6'); c.rectangle(X-w/2,Y-h,w,h); c.set_line_width(5); c.set_source_rgb(*hx('#7a4b22')); c.stroke()
        for a in range(3):
            for b in range(4): c.rectangle(X-w/2+10+a*(w-20)/3+2,Y-h+10+b*(h-16)/4,(w-20)/3-6,(h-16)/4-8); fill(c,'#b98a4a')
        ell(c,X,Y-h-20,19,19,'#7a4b22'); text(c,str(n),X,Y-h-10,28,'#ffffff')
    hs(-95,25,66,92,2); hs(140,30,66,92,3); hs(22,-10,78,112,1)
    ship(c,-232,142,.62,t)
    c.set_dash([16,13],0); c.set_line_width(7); c.set_line_cap(0); c.set_source_rgb(*hx('#c1121f')); pr=io((u-.45)/.9); N=40; c.new_path()
    for i in range(int(N*pr)+1):
        q=i/N; X=(1-q)**2*-170+2*q*(1-q)*-60+q*q*22; Y=(1-q)**2*125+2*q*(1-q)*150+q*q*22; c.line_to(X,Y)
    c.stroke(); c.set_dash([]); cross(c,22,22,1.25*back((u-1.3)/.3)); c.restore()
def shovel(c,x,y,k,r):
    c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k); rr(c,-3,-34,6,70,2.5); fill(c,'#8d5a2b'); rr(c,-10,-38,20,7,3); fill(c,'#5b3517'); c.new_path(); c.move_to(-12,32); c.line_to(12,32); c.curve_to(13,50,7,58,0,62); c.curve_to(-7,58,-13,50,-12,32); fill(c,'#868e96'); c.restore()
VILLAS=[(330,1222,.92),(680,1222,.92),(505,1256,.86),(836,1186,.82),(180,1186,.82),(106,1128,.7)]
PALMS=[(215,1135,.8,-7),(800,1140,.78,7),(400,1173,.78,5),(300,1150,.74,-5),(612,1168,.74,6),(505,1190,.95,6)]
FOLK=[(236,1216,1),(432,1228,3),(448,1196,0),(596,1198,4)]
LAND=.42; DROP=S[3]+.35; SPL=DROP+.55; PAL=S[4]+1.0; HUG=S[4]+1.75; WIDE=S[5]+2.35; MAP=S[6]+1.35; DIG=S[7]-.05
TUB=(768,1259)
def frame(c,t):
    n=max(i for i in range(8) if i==0 or t>=S[i]-.12); u=t-S[n]; z=math.exp(tr('Cam','z',t)); fx,fy=tr('Cam','x',t),tr('Cam','y',t)
    up=cl((z-1)/.62); c.save(); c.translate(CX,1000+130*up); c.scale(z,z); c.translate(-fx,-fy); sky(c,t)
    ell(c,CX,1100,530,205,'#8be6ee',.45); ell(c,CX,1088,484,178,'#f3d9a4'); ell(c,CX,1055,410,128,'#57b76a'); NOLAB[0]=z>1.3
    house(c,CX,1000,.96,1,20); house(c,255,1095,.95,2,20); house(c,*H3[:2],.95,3,5,t=t)
    palm(c,62,1112,.92,10,t); palm(c,950,1112,.92,-14,t); garland(c,950,1112,.92,-14,t); O=[]
    for x,y,q,l in PALMS: O.append((y,lambda x=x,y=y,q=q,l=l: palm(c,x,y,q,l,t)))
    for x,y,k in VILLAS: O.append((y,lambda x=x,y=y,k=k: villa(c,x,y,k,1)))
    for x,y,s in FOLK: O.append((y+1,lambda x=x,y=y,s=s: person(c,x+5*math.sin(t*.9+s),y,1.0,s,t,wave=(s%2==0 and t>S[2]))))
    for y,f in sorted(O,key=lambda o:o[0]): f()
    pier(c); T=lambda i: S[i]<t<S[i]+D[i]-.05
    person(c,628,1266,1.15,2,t); cap(c,628,1266-abs(math.sin(t*7+2*1.7))*2.5*1.15,1.15)
    octo(c,936,1261,1.25,t,look=-1)
    ship(c,1066,1378,1.3,t); villa7(c,t,True)
    tubpalm(c,*TUB,cl((t-PAL)/.55),t)
    px,py=tr('Pir','x',t),tr('Pir','y',t); hug=io((t-HUG)/.3)*(1-io((t-S[6]+.35)/.25)); cry=io((t-S[3]-.15)/.35)*(1-io((t-S[5]-1.2)/.5)); arm=1-io((t-S[2]-2.0)/.5)
    cx,cy=tr('Crab','x',t),tr('Crab','y',t)
    shock=.25<t<1.1
    mermaid(c,500,1352,1.5,t,0,hold_coin=True,hold_roof=False,look=1,wave=t>S[5]+1)
    splash(c,764,1338,t-SPL,1)
    if t>DIG+.55: cross(c,452,1040,(1.05+.1*math.sin(t*7))*back((t-DIG-.55)/.3))
    hcrab(c,cx,cy,1.25,t,talk=T(1) or T(4),look=1 if t<DIG else -1,shock=shock)
    if t>DIG+.45: shovel(c,cx+46,cy-34,1.05,.12+.1*math.sin(t*6))
    pirate(c,px,py,1.25,t,talk=T(0) or T(3) or T(6),arm=arm,sab=t<DROP,cry=cry,hug=hug,air=t<LAND-.02,mapk=1 if t>MAP-.15 and t<DIG else 0)
    if DROP<=t<SPL: sabre(c,tr('Sab','x',t),tr('Sab','y',t),1.3,tr('Sab','r',t))
    if n==5 and t<WIDE+.1: tag(c,TUB[0]-22,TUB[1]-206,'от @dilent02',20,k=back((t-S[5]-.3)/.3))
    if n==5 and t>WIDE+.95: tag(c,px,py-176,'ПИРАТ · гость',28,k=back((t-WIDE-.95)/.3))
    c.restore()
    g=C.LinearGradient(0,0,0,560); g.add_color_stop_rgba(0,0,0,0,.5); g.add_color_stop_rgba(1,0,0,0,0); c.set_source(g); c.rectangle(0,0,W,560); c.fill()
    g=C.LinearGradient(0,1400,0,H); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,.7); c.set_source(g); c.rectangle(0,1400,W,520); c.fill()
    rr(c,58,165,216,68,14); fill(c,'#ff2d55'); text(c,'ДЕНЬ 12',166,214,40,'#ffffff')
    if n==0: title(c,'ПИРАТ','НА ОСТРОВЕ!',-1,t)
    elif n==1: title(c,'МЫ ЗА ТЕБЯ','ГОЛОСОВАЛИ',S[1]+1.2,t)
    elif n==2:
        title(c,'ПУСТИТЬ','ИЛИ ПРОГНАТЬ?',S[2]-.1,t,S[2]+1.55); title(c,'РЕШЕНО:','ПУСТИТЬ!',S[2]+2.1,t)
        bubble(c,CX,600,'@dilent02','пустить',back((u-.35)/.3),'#3a86ff'); pill(c,'Пустить 1 : 0 Прогнать',1490,k=back((u-2.2)/.3))
    elif n==3: title(c,'МЕНЯ?','ПУСТИТЬ?',S[3]-.1,t)
    elif n==4: title(c,'НЕ ПЛАЧЬ,','ПИРАТ',S[4]-.1,t)
    elif n==5:
        title(c,'ПАЛЬМА №7','ВЫРОСЛА!',S[5]-.1,t,WIDE); title(c,'НОВЫХ ЖИТЕЛЕЙ: 0','ЗАТО ПИРАТ!',WIDE+.3,t)
        pill(c,'Жителей: 45 / 60',1470,k=back((t-WIDE-.7)/.3)); pill(c,'Вилл: 7 · Пальм: 7',1580,'#30d158',k=back((t-WIDE-1.0)/.3),size=44)
    elif n==6:
        title(c,'КАРТА','КЛАДА!',S[6]+.7,t,S[6]+2.2); title(c,'КЛАД','ПОД ДОМОМ №1',S[6]+2.35,t); tmap(c,CX,740,back((t-MAP)/.35)*(1-io((t-DIG+.2)/.18)),t,t-MAP)
    else:
        title(c,'КОПАЕМ','ИЛИ НЕ ТРОГАЕМ?',S[7]-.05,t)
        pill(c,'ПИШИ В КОММЕНТЫ',1450,'#30d158',k=back((u-2.1)/.35)*(1+.035*math.sin(t*8)),size=54)
        if u>2.4: text(c,'1 комментарий = 1 пальма',CX,1558,38,'#ffffff',f='Inter ExtraBold'); text(c,'Нас 45 · Квартира №46 свободна',CX,1610,34,'#ffd60a',f='Inter ExtraBold')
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
