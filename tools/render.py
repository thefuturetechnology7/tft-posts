"""Voice+music reel renderer (1080x1920, 60fps). Run from repo root: python3 tools/render.py v57 v58"""
import sys, os, math, wave, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from spec import V as V5
from spec6 import V as V6
from spec7 import V as V7
V = V5 + V6 + V7
W,H,FPS = 1080,1920,60
NAVY=(14,27,61); ORANGE=(255,122,26); RED=(228,59,64); GREEN=(46,184,80); BG=(244,247,252); WHITE=(255,255,255); PALE=(221,229,245); GREY=(125,141,185)
FP = glob.glob("/usr/share/fonts/**/Poppins-Bold.ttf", recursive=True)[0]
FM = glob.glob("/usr/share/fonts/**/Poppins-Medium.ttf", recursive=True)[0]
def F(s, p=FP): return ImageFont.truetype(p, s)
def text(d, xy, t, size, fill, maxw=980, p=FP):
    while F(size,p).getlength(t) > maxw: size -= 2
    d.text(xy, t, font=F(size,p), fill=fill, anchor="mm")
def base(title):
    im = Image.new("RGB",(W,H),BG); d = ImageDraw.Draw(im)
    d.rectangle([0,0,W,118],fill=NAVY); d.rectangle([0,118,W,130],fill=ORANGE)
    text(d,(540,60),"THE FUTURE TECHNOLOGY",46,WHITE)
    text(d,(540,330),title,68,NAVY)
    return im
def row(text_, badge, colour, tick=False):
    im = Image.new("RGBA",(956,148),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([2,2,953,145],30,fill=WHITE,outline=NAVY,width=4)
    d.ellipse([24,40,92,108],fill=colour); d.text((58,74),badge,font=F(40),fill=WHITE,anchor="mm")
    text(d,(478,74),text_,52,NAVY,680)
    if tick:
        d.ellipse([860,40,928,108],fill=GREEN); d.line([876,75,890,90,914,60],fill=WHITE,width=10,joint="curve")
    return im
def art(kind, mark, t):
    im = Image.new("RGBA",(W,640),(0,0,0,0)); d = ImageDraw.Draw(im); cx,cy = 540,320
    if kind=="phone":
        d.rounded_rectangle([390,20,690,620],46,fill=NAVY); d.rounded_rectangle([408,58,672,580],14,fill=PALE); d.rounded_rectangle([500,34,580,46],6,fill=GREY)
    elif kind=="laptop":
        d.rounded_rectangle([230,80,850,480],26,fill=NAVY); d.rectangle([254,104,826,456],fill=PALE)
        d.polygon([(160,480),(920,480),(980,540),(100,540)],fill=GREY); d.rounded_rectangle([470,492,610,518],8,fill=NAVY)
    elif kind=="tv":
        d.rounded_rectangle([140,70,940,520],24,fill=NAVY); d.rectangle([164,94,916,496],fill=PALE)
        d.rectangle([505,520,575,580],fill=NAVY); d.rounded_rectangle([370,575,710,610],10,fill=NAVY)
    else:
        d.rounded_rectangle([140,90,690,450],22,fill=NAVY); d.rectangle([164,114,666,426],fill=PALE)
        d.rectangle([385,450,445,530],fill=NAVY); d.rounded_rectangle([280,525,550,555],10,fill=NAVY)
        d.rounded_rectangle([730,90,940,555],22,fill=NAVY); d.ellipse([805,130,865,190],outline=ORANGE,width=10)
        for y in (260,300,340): d.rounded_rectangle([765,y,905,y+14],6,fill=GREY)
    mx = {"pc":415,"laptop":540,"tv":540,"phone":540}[kind]
    my = {"pc":270,"laptop":280,"tv":295,"phone":320}[kind]
    k = 1+0.06*math.sin(t*5); r = int(92*k)
    good = mark in ("sound","transfer","speed","net","sync")
    d.ellipse([mx-r,my-r,mx+r,my+r],fill=ORANGE if mark in ("sound","transfer","speed","net","sync","dim","clock","bolt","color","cursor","restart","water") else RED)
    w=WHITE
    def L(pts,wd=16): d.line([(mx+x,my+y) for x,y in pts],fill=w,width=wd,joint="curve")
    if mark=="x": L([(-36,-36),(36,36)]); L([(36,-36),(-36,36)])
    elif mark in ("warn","red"): L([(0,-48),(0,12)],20); d.ellipse([mx-12,my+30,mx+12,my+54],fill=w)
    elif mark=="sound":
        d.polygon([(mx-48,my-18),(mx-22,my-18),(mx+8,my-46),(mx+8,my+46),(mx-22,my+18),(mx-48,my+18)],fill=w)
        for i,a in enumerate((28,52)): d.arc([mx+8-a,my-a,mx+8+a,my+a],-45,45,fill=w,width=9)
    elif mark=="bolt": d.polygon([(mx+10,my-60),(mx-34,my+8),(mx-4,my+8),(mx-12,my+60),(mx+34,my-10),(mx+4,my-10)],fill=w)
    elif mark=="clock": d.ellipse([mx-54,my-54,mx+54,my+54],outline=w,width=10); L([(0,-34),(0,0),(28,14)],10)
    elif mark=="dim":
        d.ellipse([mx-24,my-24,mx+24,my+24],fill=w)
        for i in range(8):
            a=i*math.pi/4; L([(40*math.cos(a),40*math.sin(a)),(60*math.cos(a),60*math.sin(a))],9)
    elif mark=="restart":
        d.arc([mx-46,my-46,mx+46,my+46],-40,250,fill=w,width=15); d.polygon([(mx+12,my-56),(mx+58,my-50),(mx+34,my-10)],fill=w)
    elif mark=="cursor": d.polygon([(mx-26,my-54),(mx+38,my+10),(mx+8,my+14),(mx+26,my+52),(mx+4,my+60),(mx-12,my+22),(mx-34,my+42)],fill=w)
    elif mark=="color":
        for x,y,c in ((-24,-20,RED),(24,-20,GREEN),(0,24,(40,100,230))): d.ellipse([mx+x-30,my+y-30,mx+x+30,my+y+30],fill=c,outline=w,width=6)
    elif mark=="spot": d.ellipse([mx-36,my-30,mx+30,my+36],fill=(0,0,0))
    elif mark=="crack": L([(-40,-60),(0,-18),(-22,8),(20,30),(6,62)],9); L([(0,-18),(46,-34)],7); L([(20,30),(54,40)],7)
    elif mark=="smoke":
        for x in (-30,0,30): L([(x,48),(x-14,20),(x+12,-12),(x-4,-48)],10)
    elif mark=="water": d.polygon([(mx,my-56),(mx-34,my+6),(mx+34,my+6)],fill=w); d.ellipse([mx-36,my-16,mx+36,my+56],fill=w)
    elif mark=="transfer": L([(-46,-20),(40,-20)],12); L([(16,-42),(44,-20),(16,2)],12); L([(46,26),(-40,26)],12); L([(-16,4),(-44,26),(-16,48)],12)
    elif mark=="speed": d.arc([mx-52,my-40,mx+52,my+64],180,360,fill=w,width=13); L([(0,12),(30,-24)],11)
    elif mark=="sync":
        for x,h in ((-44,30),(-22,54),(0,22),(22,48),(44,28)): L([(x,-h),(x,h)],12)
    elif mark=="net":
        d.ellipse([mx-10,my+28,mx+10,my+48],fill=w)
        for a in (34,62,90): d.arc([mx-a,my+38-a,mx+a,my+38+a],225,315,fill=w,width=11)
    return im
def end_card():
    im = base("Hum repair karte hain"); d = ImageDraw.Draw(im)
    for i,s in enumerate(["Computer Repair","Laptop Repair","Mobile Repair","TV Repair","Gaming PC Build"]):
        y=400+i*70; d.rounded_rectangle([260,y,820,y+58],29,fill=WHITE,outline=NAVY,width=3); text(d,(540,y+30),s,34,NAVY)
    d.rounded_rectangle([50,770,1030,1250],40,fill=NAVY)
    text(d,(540,830),"Call / WhatsApp",48,WHITE)
    d.rounded_rectangle([120,880,960,1000],60,fill=ORANGE); text(d,(540,942),"9887753725",88,WHITE)
    text(d,(540,1070),"E-94 Shop No. 5, Yuvanshu Residency, near R.K Furniture",32,WHITE,p=FM)
    text(d,(540,1115),"Murlipura Scheme, Sikar Road, Jaipur, Rajasthan",32,WHITE,p=FM)
    text(d,(540,1190),"Play. Repair. Upgrade.",44,ORANGE)
    return im
SR=48000
def rd(p):
    w=wave.open(p); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if w.getnchannels()==2: a=a.reshape(-1,2).mean(1)
    return np.interp(np.arange(int(len(a)*SR/r))*r/SR, np.arange(len(a)), a)
def music(n, seed):
    rng=np.random.default_rng(seed); out=np.zeros(n); beat=int(SR*60/rng.integers(96,116)); root=rng.choice([110,123.5,130.8,146.8])
    prog=[0,5,7,3]
    for i in range(n//beat+1):
        s=i*beat; f=root*2**(prog[(i//4)%4]/12)
        def add(off,sig):
            a=s+off; b=min(n,a+len(sig))
            if a<n: out[a:b]+=sig[:b-a]
        t=np.arange(int(SR*.18))/SR; add(0,0.6*np.sin(2*np.pi*(50+70*np.exp(-t*30))*t)*np.exp(-t*18))
        add(beat//2,0.08*rng.standard_normal(int(SR*.04))*np.exp(-np.arange(int(SR*.04))/SR*90))
        t=np.arange(beat)/SR; add(0,0.22*np.sin(2*np.pi*f/2*t)*np.exp(-t*3))
        for j,m in enumerate((0,4,7,12)):
            tt=np.arange(beat//4)/SR; add(j*beat//4,0.12*np.sin(2*np.pi*f*2*2**(m/12)*tt)*np.exp(-tt*14))
    return out
def render(v):
    vid=v["id"]
    names=[f"{vid}_s{i}" for i in range(1,5)]+["common_end"]
    voices=[rd(f"voice/out/{n}__hi_IN-pratham-medium.wav") for n in names]
    durs=[len(a)/SR+0.6 for a in voices]
    durs=[math.ceil(x*FPS)/FPS for x in durs]
    total=sum(durs); n=int(total*SR)
    vo=np.zeros(n); duck=np.ones(n); s=0
    for a,du in zip(voices,durs):
        i=int((s+0.25)*SR); a=a/max(1e-6,np.abs(a).max())*0.85; vo[i:i+len(a)]+=a[:n-i]; duck[i:i+len(a)]=0.28; s+=du
    duck=np.convolve(duck,np.ones(4800)/4800,"same")
    mix=vo+music(n,int(vid[1:]))*duck*0.6
    mix=np.tanh(mix*1.4)/math.tanh(1.4)*0.89
    wp=f"/tmp/{vid}.wav"; w=wave.open(wp,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wp,
        "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",f"reels/{vid}.mp4"],stdin=subprocess.PIPE)
    titles=[v["title"],"Pehle ye dekhein","Hum kaise theek karte hain",{"v80":"Data transfer","v81":"Refresh rate check","v102":"Dual monitor setup","v112":"Old PC upgrade","v119":"Typing problem","v123":"Website problem","v125":"Power supply check","v128":"Signal problem"}.get(v["id"], v["area"]+" repair")]
    bases=[base(t) for t in titles]+[end_card()]
    rows=[[row(t,"!",RED) for t in v["signs"]],[],[row(t,str(i+1),ORANGE) for i,t in enumerate(v["steps"])],[row(t,str(i+1),ORANGE,True) for i,t in enumerate(v["check"])]]
    sheet=[]
    for sc,(b,du) in enumerate(zip(bases,durs)):
        last=None
        for fr in range(int(round(du*FPS))):
            t=fr/FPS; moving = sc==1 or (sc<4 and t<2.5)
            if moving or last is None:
                im=b.copy()
                if sc in (0,2,3):
                    for i,r in enumerate(rows[sc]):
                        q=min(1,max(0,(t-0.25-i*0.45)/0.35))
                        if q>0:
                            y={0:450,2:470,3:440}[sc]+i*{0:190,2:250,3:185}[sc]
                            im.paste(r,(62+int((1-q)**3*1050),y),r)
                elif sc==1:
                    a=art(v["art"],v["mark"],t); im.paste(a,(0,430),a); text(ImageDraw.Draw(im),(540,1180),v["tip"],52,RED)
                last=im.tobytes()
            p.stdin.write(last)
            if fr==int(du*FPS)-2: sheet.append(Image.frombytes("RGB",(W,H),last).resize((216,384)))
    p.stdin.close(); assert p.wait()==0
    s=Image.new("RGB",(1080,384)); 
    for i,x in enumerate(sheet): s.paste(x,(i*216,0))
    s.save(f"/home/claude/work3/{vid}.png"); print(vid,round(total,1),flush=True)
if __name__=="__main__":
    for v in V:
        if v["id"] in sys.argv[1:]: render(v)
