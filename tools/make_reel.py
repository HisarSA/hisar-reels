import subprocess, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
files = open('/home/claude/work/files.txt').read().split('\n')
W,H,FPS = 1080,1920,30
G="/usr/share/fonts/truetype/google-fonts/"
def LORA(size):
    f=ImageFont.truetype(G+"Lora-Variable.ttf",size)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f
def POP(size): return ImageFont.truetype(G+"Poppins-Bold.ttf",size)
FONTS=[LORA,POP,LORA,LORA,POP]  # per caption scene
# (start,end,image index,(zoom0,zoom1),(panx,pany))
SH=[(0,3,118,(1.0,1.18),(0,0)),(3,9,76,(1.15,1.0),(0.5,0)),(9,15,111,(1.0,1.2),(0,0.2)),
    (15,18.5,61,(1.0,1.18),(0,-0.3)),(18.5,22,91,(1.15,1.0),(0.3,0)),(22,28,108,(1.0,1.2),(0,0.1))]
CAP=[(0,3,84,["Ramadan Umrah from Johannesburg: what is actually included?"]),
 (3,9,60,["15 days","22 Feb to 9 Mar 2027","Quad room, per person:","R37 900 Johannesburg","R38 900 Durban","R41 900 Cape Town"]),
 (9,15,68,["A guide for every group of 40, plus headsets for Tawaf and Ziyarat"]),
 (15,22,68,["Pre-Umrah seminars, guided tours in Makkah and Madinah"]),
 (22,28,62,["Sehri and fresh halal meals by our Turkish chefs","Message us on WhatsApp","@hisaruniversal"])]
DUR=28.0
def cover(i):
    im=Image.open(files[i]).convert('RGB'); s=max(W/im.width,H/im.height)*1.3
    bgim=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); return bgim
imgs={k[2]:cover(k[2]) for k in SH}
def shot(k,t):
    s,e,i,(z0,z1),(px,py)=k; im=imgs[i]
    base=max(W/im.width,H/im.height)  # scale relative so min cover
    p=(t-s)/(e-s); z=(z0+(z1-z0)*p)/1.3*1.3
    cw,ch=W/ (im.width and 1), H
    # crop window in im coords
    sc=1.3/ (z/1.0) if False else 1.0
    zoom=z/1.3*1.0*1.3  # = z
    cwid=im.width/1.3*1.0/ z*1.0*1.0
    cwid=W/ (1.3)/ (z/1.3) if False else W*1.3/z*1.0/1.0
    cwid=min(W*1.3/z, im.width); chei=min(H*1.3/z, im.height)
    # keep aspect 9:16
    if cwid/chei>W/H: cwid=chei*W/H
    else: chei=cwid*H/W
    cx=im.width/2+px*(im.width-cwid)/2*(0.5+0.5*p*2-0.5)*1; cy=im.height/2+py*(im.height-chei)/2
    x0=max(0,min(im.width-cwid,cx-cwid/2)); y0=max(0,min(im.height-chei,cy-chei/2))
    return im.crop((int(x0),int(y0),int(x0+cwid),int(y0+chei))).resize((W,H),Image.BILINEAR)
def wrap(d,text,f,maxw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: out.append(cur);cur=w
    out.append(cur);return out
grad=np.zeros((H,W,4),dtype='uint8')
ys=np.linspace(0,1,H)[:,None]
grad[...,3]=np.broadcast_to((np.clip((ys-0.25)/0.75,0,1)**1.3*190).astype('uint8'),(H,W))
GR=Image.fromarray(grad,'RGBA')
def frame(t):
    cur=[k for k in SH if k[0]<=t<k[1]][0]; im=shot(cur,t)
    for k in SH:
        if k is not cur and abs(t-k[0])<0.4 and k[0]>0 and t>=k[0]-0.0: pass
    idx=SH.index(cur)
    if idx>0 and t-cur[0]<0.4:
        prev=SH[idx-1]; a=(t-cur[0])/0.4
        im=Image.blend(shot(prev,t),im,a)
    im=im.convert('RGBA'); im.alpha_composite(GR); d=ImageDraw.Draw(im)
    f=POP(40); lab="UMRAH TODAY"; tw=d.textlength(lab,font=f)
    d.rounded_rectangle([(W-tw)/2-36,150,(W+tw)/2+36,240],20,fill=(255,255,255,235)); d.text(((W-tw)/2,165),lab,font=f,fill=(12,70,55,255))
    for ci,(s,e,size,lines) in enumerate(CAP):
        if s<=t<e:
            a=min(1,(t-s)/0.35); a=1-(1-a)**3
            ft=FONTS[ci](size); lh=int(size*1.3)
            L=[]
            for ln in lines: L+=wrap(d,ln,ft,W-140)
            tot=lh*len(L); y0=(1500 if len(L)<5 else 1450)-tot//2+ (0 if s>0 else -450) +int((1-a)*40)
            lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay); al=int(255*a)
            for j,ln in enumerate(L):
                x=(W-ld.textlength(ln,font=ft))/2; y=y0+j*lh
                ld.text((x+3,y+3),ln,font=ft,fill=(0,0,0,int(al*.7))); ld.text((x,y),ln,font=ft,fill=(255,255,255,al))
            im=Image.alpha_composite(im,lay)
    d=ImageDraw.Draw(im); d.rectangle([0,H-14,int(W*t/DUR),H],fill=(255,214,102,255))
    return im.convert('RGB')
out=sys.argv[1]
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t",str(DUR),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait();print('exit',p.returncode)
