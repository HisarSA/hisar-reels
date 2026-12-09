import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
G="/usr/share/fonts/truetype/google-fonts/"
def LORA(s):
    f=ImageFont.truetype(G+"Lora-Variable.ttf",s)
    try:f.set_variation_by_axes([500])
    except Exception:pass
    return f
def POP(s,b="Poppins-Medium.ttf"):return ImageFont.truetype(G+b,s)
TURQ=(20,178,180);GREEN=(37,211,102);WHITE=(255,255,255)
REST=[l.strip() for l in open('/home/claude/clips/rest.txt')]
PEX=[l.strip() for l in open('/home/claude/clips/pex.txt')]
NEW=[l.strip() for l in open('/home/claude/clips/new.txt')]
SETS={
 'umrah':[REST[82],NEW[8],REST[38],PEX[5],REST[76],REST[80],REST[85],REST[73]],
 'hajj':[REST[64],NEW[10],REST[28],REST[78],REST[22],REST[62],REST[85],REST[38]]}
title,sub,setname,out=sys.argv[1:5]
files=SETS[setname];SD=3.0;DUR=SD*len(files)+1.0;XF=0.5
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def spaced(d,txt,font,x,y,fill,sp):
    for ch in txt:
        d.text((x,y),ch,font=font,fill=fill);x+=d.textlength(ch,font=font)+sp
def spw(d,txt,font,sp):return sum(d.textlength(c,font=font)+sp for c in txt)-sp
ys=np.linspace(0,1,H)[:,None];g=np.zeros((H,W,4),'uint8');g[...,0]=6;g[...,1]=24;g[...,2]=60
g[...,3]=np.broadcast_to((np.clip((ys-0.55)/0.45,0,1)**1.3*150+np.clip((0.22-ys)/0.22,0,1)*60).astype('uint8'),(H,W))
GR=Image.fromarray(g,'RGBA')
class Reader:
    def __init__(s,path,dur):
        s.p=subprocess.Popen(["ffmpeg","-loglevel","error","-ss","0.3","-t",str(dur+0.2),"-i",path,"-an","-vf","fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE);s.last=None
    def get(s):
        b=s.p.stdout.read(W*H*3)
        if len(b)==W*H*3:s.last=np.frombuffer(b,dtype='uint8').reshape(H,W,3)
        return s.last
    def close(s):
        try:s.p.kill()
        except Exception:pass
rd=[None]*len(files);prevlast=None
def video(t):
    global prevlast
    i=min(int(t//SD),len(files)-1);lt=t-i*SD
    if rd[i] is None:
        if i>0 and rd[i-1] is not None:prevlast=rd[i-1].last;rd[i-1].close()
        rd[i]=Reader(files[i],SD+XF)
    a=rd[i].get().astype('float32')
    if i>0 and lt<XF and prevlast is not None:
        k=ease(lt/XF);a=prevlast.astype('float32')*(1-k)+a*k
    return a
def frame(t):
    a=video(t)
    im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGB').convert('RGBA');im.alpha_composite(GR)
    end=len(files)*SD-0.2
    lay=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(lay)
    # opening title
    ta=ease((t-0.6)/0.9)*(1-ease((t-4.6)/0.8))
    if ta>0:
        f=LORA(112);tw=spw(d,title,f,10);y=1380
        spaced(d,title,f,(W-tw)/2+3,y+3,(0,0,0,int(120*ta)),10);spaced(d,title,f,(W-tw)/2,y,WHITE+(int(255*ta),),10)
        f2=POP(34);sw=spw(d,sub,f2,8);spaced(d,sub,f2,(W-sw)/2,y+150,TURQ+(int(255*ta),),8)
    # end card
    ea=ease((t-end)/0.8)
    if ea>0:
        ov=Image.new('RGBA',(W,H),(6,24,60,int(205*ea)));lay=Image.alpha_composite(lay,ov);d=ImageDraw.Draw(lay)
        al=int(255*ea)
        for txt,f,c,y,sp in [("Hisar Universal",LORA(92),WHITE,780,4),("@hisaruniversal",POP(46),TURQ,930,2),("WhatsApp +27 65 510 4504",POP(44),GREEN,1010,1)]:
            w=spw(d,txt,f,sp);spaced(d,txt,f,(W-w)/2,y,c+(al,),sp)
    im=Image.alpha_composite(im,lay)
    return im.convert('RGB')
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t",str(DUR),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
for n in range(int(DUR*FPS)):p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();p.wait();print('exit',p.returncode)
