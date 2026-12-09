import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
files=open('/home/claude/work/files.txt').read().split('\n')
W,H,FPS,DUR=1080,1920,30,28.0
G="/usr/share/fonts/truetype/google-fonts/"
def LORA(s):
    f=ImageFont.truetype(G+"Lora-Variable.ttf",s)
    try:f.set_variation_by_axes([700])
    except Exception:pass
    return f
def POP(s):return ImageFont.truetype(G+"Poppins-Bold.ttf",s)
GOLD=(255,206,84);WHITE=(255,255,255)
# shots: start,end,img,zoom0,zoom1,pan(dx,dy in -1..1)
PEX=[l.strip() for l in open('/home/claude/clips/pex.txt')]
NEW=[l.strip() for l in open('/home/claude/clips/new.txt')]
def F(k,i):return (PEX if k=='p' else NEW)[i]
# (start,end,file,seek)  clip indexes = contact-sheet labels (new set: label-20)
SH=[(0,1.7,F('n',8),0.3),(1.7,3,F('n',4),0.3),
    (3,5.5,F('n',16),0.3),(5.5,7.5,F('p',12),0.3),(7.5,9,F('p',16),0.4),
    (9,11.5,F('p',5),0.3),(11.5,13.5,F('n',13),0.3),(13.5,15,F('n',17),0.3),
    (15,17.3,F('n',9),0.3),(17.3,19.6,F('p',13),0.3),(19.6,22,F('p',17),0.3),
    (22,25,F('p',15),0.3),(25,28,F('n',10),0.3)]
# captions: start,end, lines of (text,size,fontfn,color), y_center
CAP=[(0,3,[("Ramadan Umrah · quad room",44,POP,WHITE),("R37 900",190,POP,GOLD),("from Johannesburg",54,LORA,WHITE),("What is included?",64,LORA,WHITE)],1330),
 (3,9,[("15 DAYS · 22 FEB – 9 MAR 2027",44,POP,WHITE),("R37 900",170,POP,GOLD),("Johannesburg, quad room, per person",40,LORA,WHITE),("Durban R38 900 · Cape Town R41 900",44,POP,WHITE)],1330),
 (9,15,[("A guide for every",72,LORA,WHITE),("group of 40",100,POP,GOLD),("plus headsets for Tawaf and Ziyarat",52,LORA,WHITE)],1330),
 (15,22,[("Pre-Umrah",70,LORA,WHITE),("SEMINARS",110,POP,GOLD),("and guided tours in Makkah and Madinah",50,LORA,WHITE)],1330),
 (22,28,[("SEHRI",130,POP,GOLD),("and fresh halal meals by our Turkish chefs",50,LORA,WHITE),("WhatsApp us",56,POP,WHITE),("@hisaruniversal",64,POP,GOLD)],1330)]
READ={}
def shot(k,t):
    s_,e_,path,ss=k
    if k not in READ:
        for o in list(READ.values()):
            try:o[0].kill()
            except Exception:pass
        p=subprocess.Popen(["ffmpeg","-loglevel","error","-ss",str(ss),"-t",str(e_-s_+0.2),"-i",path,"-an","-vf","fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
        READ[k]=[p,None]
    st=READ[k];buf=st[0].stdout.read(W*H*3)
    if len(buf)==W*H*3:st[1]=buf
    im=Image.frombuffer('RGB',(W,H),st[1],'raw','RGB',0,1)
    p_=(t-s_)/(e_-s_);z=1+0.07*p_+0.06*max(0,1-(t-s_)/0.25)**2
    cw,ch=W/z,H/z;x0=(W-cw)/2;y0=(H-ch)/2
    return im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H),Image.BILINEAR)
ys=np.linspace(0,1,H)[:,None];g=np.zeros((H,W,4),'uint8')
g[...,3]=np.broadcast_to((np.clip((ys-0.3)/0.7,0,1)**1.2*215).astype('uint8'),(H,W))
GR=Image.fromarray(g,'RGBA')
yy,xx=np.mgrid[0:H,0:W];VG=(1-0.45*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/2)[...,None].astype('float32')
RNG=np.random.default_rng(1);GN=[(RNG.normal(0,7,(H,W,1))).astype('float32') for _ in range(4)]
def grade(im,t,cur):
    a=np.asarray(im).astype('float32')/255.0
    a=a+0.35*(a-0.5)*(1-np.abs(a-0.5)*2)*0.6   # soft S-curve
    a[...,0]*=1.05;a[...,2]*=0.94              # warm tint
    a=a*VG*255+GN[int(t*FPS)%4]
    k=max(0,1-(t-cur[0])/0.14)                  # white flash on cut
    if cur[0]>0 and k>0:a=a+(255-a)*0.55*k
    return Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGB')
WC={}
def wimg(txt,size,fn,col):
    k=(txt,size,fn.__name__,col)
    if k not in WC:
        f=fn(size);b=f.getbbox(txt);st=max(3,size//22)
        im=Image.new('RGBA',(b[2]+2*st+8,int(size*1.5)),(0,0,0,0));d=ImageDraw.Draw(im)
        d.text((st+2+3,6+3),txt,font=f,fill=(0,0,0,150))
        d.text((st+2,6),txt,font=f,fill=col+(255,),stroke_width=st,stroke_fill=(0,0,0,255)) if False else d.text((st+2,6),txt,font=f,fill=col+(255,))
        WC[k]=(im,f)
    return WC[k]
def layout():
    out=[]
    for ci,(s,e,lines,yc) in enumerate(CAP):
        items=[];tot=0;rows=[]
        for (txt,size,fn,col) in lines:
            f=fn(size);words=txt.split(' ')
            # wrap by words to W-120
            cur=[];rws=[]
            for w in words:
                t=' '.join(cur+[w])
                if f.getlength(t)<=W-120 or not cur:cur.append(w)
                else:rws.append(cur);cur=[w]
            rws.append(cur)
            for r in rws:rows.append((r,size,fn,col,f))
        lh=[int(r[1]*1.22) for r in rows];tot=sum(lh);y=yc-tot//2
        n=0
        for (r,size,fn,col,f),h in zip(rows,lh):
            full=' '.join(r);x=(W-f.getlength(full))/2
            for w in r:
                items.append((s+0.15+n*0.11,w,size,fn,col,x,y,f));x+=f.getlength(w+' ');n+=1
            y+=h
        out.append((s,e,items))
    return out
LAY=layout()
def frame(t):
    cur=[k for k in SH if k[0]<=t<k[1]][0];im=grade(shot(cur,t),t,cur).convert('RGBA');im.alpha_composite(GR)
    d=ImageDraw.Draw(im);f=POP(38);lab="UMRAH TODAY";tw=d.textlength(lab,font=f)
    d.rounded_rectangle([(W-tw)/2-34,140,(W+tw)/2+34,224],42,fill=(255,206,84,255));d.text(((W-tw)/2,152),lab,font=f,fill=(10,60,48,255))
    for s,e,items in LAY:
        if s<=t<e:
            for (ts,w,size,fn,col,x,y,f) in items:
                a=(t-ts)/0.18
                if a<=0:continue
                a=min(1,a);sc=1+0.35*(1-a)**2;al=a
                wi,_=wimg(w,size,fn,col)
                if sc!=1:wi=wi.resize((int(wi.width*sc),int(wi.height*sc)),Image.BILINEAR)
                if al<1:
                    arr=np.array(wi);arr[...,3]=(arr[...,3]*al).astype('uint8');wi=Image.fromarray(arr,'RGBA')
                ox=int(x-(wi.width-f.getlength(w))/2);oy=int(y-(wi.height-size*1.5)/2)
                im.alpha_composite(wi,(max(0,ox),max(0,oy))) if ox>=0 and oy>=0 and ox+wi.width<=W else im.paste(wi,(ox,oy),wi)
    d=ImageDraw.Draw(im);d.rectangle([0,H-14,int(W*t/DUR),H],fill=(255,206,84,255))
    return im.convert('RGB')
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t",str(DUR),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)):p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait();print('exit',p.returncode)
