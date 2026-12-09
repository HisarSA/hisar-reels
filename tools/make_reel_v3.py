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
SH=[(0,1.5,118,1.0,1.15,(0,0)),(1.5,3,82,1.15,1.0,(0,0.3)),
    (3,5,76,1.0,1.18,(0,0)),(5,7,107,1.15,1.0,(0.2,0)),(7,9,106,1.0,1.18,(-0.2,0.2)),
    (9,11,111,1.0,1.2,(0,0.2)),(11,13,100,1.15,1.0,(0.3,0)),(13,15,109,1.0,1.2,(0,0.1)),
    (15,17.3,61,1.0,1.18,(0,-0.3)),(17.3,19.6,91,1.15,1.0,(0.3,0)),(19.6,22,94,1.0,1.15,(0,0)),
    (22,25,108,1.0,1.2,(0,0.1)),(25,28,90,1.15,1.0,(0,0.4))]
# captions: start,end, lines of (text,size,fontfn,color), y_center
CAP=[(0,3,[("Ramadan Umrah · quad room",44,POP,WHITE),("R37 900",190,POP,GOLD),("from Johannesburg",54,LORA,WHITE),("What is included?",64,LORA,WHITE)],1330),
 (3,9,[("15 DAYS · 22 FEB – 9 MAR 2027",44,POP,WHITE),("R37 900",170,POP,GOLD),("Johannesburg, quad room, per person",40,LORA,WHITE),("Durban R38 900 · Cape Town R41 900",44,POP,WHITE)],1330),
 (9,15,[("A guide for every",72,LORA,WHITE),("group of 40",100,POP,GOLD),("plus headsets for Tawaf and Ziyarat",52,LORA,WHITE)],1330),
 (15,22,[("Pre-Umrah",70,LORA,WHITE),("SEMINARS",110,POP,GOLD),("and guided tours in Makkah and Madinah",50,LORA,WHITE)],1330),
 (22,28,[("SEHRI",130,POP,GOLD),("and fresh halal meals by our Turkish chefs",50,LORA,WHITE),("WhatsApp us",56,POP,WHITE),("@hisaruniversal",64,POP,GOLD)],1330)]
def cover(i):
    im=Image.open(files[i]).convert('RGB');s=max(W/im.width,H/im.height)*1.4
    return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
IM={k[2]:cover(k[2]) for k in SH}
def shot(k,t):
    s,e,i,z0,z1,(px,py)=k;im=IM[i];p=(t-s)/(e-s)
    z=z0+(z1-z0)*p
    punch=1+0.07*max(0,1-(t-s)/0.25)**2   # zoom punch on each cut
    z*=punch
    cw=min(W*1.4/z,im.width);ch=min(H*1.4/z,im.height)
    if cw/ch>W/H:cw=ch*W/H
    else:ch=cw*H/W
    cx=im.width/2+px*(im.width-cw)/2*(2*p-1);cy=im.height/2+py*(im.height-ch)/2
    x0=max(0,min(im.width-cw,cx-cw/2));y0=max(0,min(im.height-ch,cy-ch/2))
    return im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H),Image.BILINEAR)
ys=np.linspace(0,1,H)[:,None];g=np.zeros((H,W,4),'uint8')
g[...,3]=np.broadcast_to((np.clip((ys-0.3)/0.7,0,1)**1.2*215).astype('uint8'),(H,W))
GR=Image.fromarray(g,'RGBA')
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
    cur=[k for k in SH if k[0]<=t<k[1]][0];im=shot(cur,t).convert('RGBA');im.alpha_composite(GR)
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
