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
def POP(s):return ImageFont.truetype(G+"Poppins-Medium.ttf",s)
TURQ=(20,178,180);GREEN=(37,211,102);WHITE=(255,255,255)
R=[l.strip() for l in open('/home/claude/clips/rest.txt')];N=[l.strip() for l in open('/home/claude/clips/new.txt')];P=[l.strip() for l in open('/home/claude/clips/pex.txt')]
TOTAL=float(sys.argv[3]);TAIL=3.5
UM=[(R[82],2),(R[57],0.5),(P[5],0),(R[76],1),(R[73],0),(R[38],0.5),(R[85],2),(R[73],0),(N[8],0)];UMEND=(R[74],0)
HJ=[(R[64],0),(N[10],2),(R[28],0),(R[78],0),(R[3],1),(N[9],0),(R[76],1),(R[73],0),(R[68],5)];HJEND=(R[85],6)
import glob
OWN=glob.glob('/mnt/user-data/uploads/26ca34f3-*.mp4')[0]
U='/mnt/user-data/uploads/'
SETS={'hajj':[(glob.glob(U+'55db2911-*.mp4')[0],1.0,0.5),(U+'15514888_3840_2160_60fps_1.mp4',1.0,0.65),(U+'198164-906869460_1.mp4',6.0,0.5),(U+'15514910_3840_2160_60fps_1.mp4',2.0,0.35),(OWN,0,0.5,31.25)]}
D=[4.0,4.0,4.0,4.0,31.25]
files=SETS[sys.argv[1]];out=sys.argv[2]
XF=0.8;ST=[sum(D[:i]) for i in range(len(D))];DUR=sum(D)+TAIL
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def spw(d,t,f,sp):return sum(d.textlength(c,font=f)+sp for c in t)-sp
def spaced(d,t,f,x,y,fill,sp):
    for c in t:d.text((x,y),c,font=f,fill=fill);x+=d.textlength(c,font=f)+sp
class Reader:
    def __init__(s,path,ss,dur,cx=0.5):
        s.p=subprocess.Popen(["ffmpeg","-loglevel","error","-ss",str(ss),"-t",str(dur),"-i",path,"-an","-vf",f"fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)*{cx}:0","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE);s.last=None
    def get(s):
        b=s.p.stdout.read(W*H*3)
        if len(b)==W*H*3:s.last=np.frombuffer(b,dtype='uint8').reshape(H,W,3)
        return s.last
    def close(s):
        try:s.p.kill()
        except Exception:pass
RD={}
def rd(i):
    if i not in RD:
        dur=D[i]+XF+(TAIL if i==len(files)-1 else 0)+0.2
        RD[i]=Reader(files[i][0],files[i][1],files[i][3] if len(files[i])>3 else dur,files[i][2] if len(files[i])>2 else 0.5)
    return RD[i]
cache={}
def fr(i,t):
    if cache.get(i,(None,-1))[1]==t:return cache[i][0]
    a=rd(i).get();cache[i]=(a,t);return a
def video(t):
    i=max(k for k in range(len(D)) if ST[k]<=t);lt=t-ST[i]
    a=fr(i,t).astype('float32')
    if i>0 and lt<XF:
        b=fr(i-1,t).astype('float32');k=ease(lt/XF);a=b*(1-k)+a*k
    elif i>0 and i-1 in RD:
        RD[i-1].close();RD.pop(i-1)
    return a
ys=np.linspace(0,1,H)[:,None];g=np.zeros((H,W,4),'uint8');g[...,0]=6;g[...,1]=24;g[...,2]=60
g[...,3]=np.broadcast_to((np.clip((ys-0.38)/0.62,0,1)*200).astype('uint8'),(H,W));GR=Image.fromarray(g,'RGBA')

CARDS=[(2.5,9.5,[("Hajj 2027",LORA,128,WHITE,0),("pre-registration is open",POP,56,(110,232,233),170)]),
 (10,15.6,[("Free. No obligation.",LORA,84,WHITE,0),("Pre-registration does not reserve a Hajj place.",POP,44,(110,232,233),150)]),
 (17.5,24.5,[("Expected 14 - 19 May 2027",LORA,76,WHITE,0),("Dates subject to the moon sighting.",POP,44,(110,232,233),130)])]
def cards(im,t):
    lay=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(lay)
    for s_,e_,lines in CARDS:
        if s_<=t<e_:
            a=ease((t-s_)/0.9)*(1-ease((t-(e_-0.9))/0.9));al=int(255*a)
            for txt,fn,size,col,dy in lines:
                f=fn(size);words=txt.split(' ');rows=[];cur=[]
                for w_ in words:
                    if f.getlength(' '.join(cur+[w_]))<=W-140 or not cur:cur.append(w_)
                    else:rows.append(cur);cur=[w_]
                rows.append(cur)
                for k,r in enumerate(rows):
                    tx=' '.join(r);x=(W-f.getlength(tx))/2;y=1290+dy+k*int(size*1.25)
                    d.text((x+3,y+3),tx,font=f,fill=(0,0,0,int(al*.9)));d.text((x,y),tx,font=f,fill=col+(al,))
    return Image.alpha_composite(im,lay)
END=DUR-TAIL+0.3
def frame(t):
    a=video(t)
    im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGB').convert('RGBA');im.alpha_composite(GR);im=cards(im,t)
    ea=ease((t-END)/1.0)
    if ea>0:
        ov=Image.new('RGBA',(W,H),(6,24,60,int(235*ea)));im=Image.alpha_composite(im,ov)
        lay=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(lay);ta=ease((t-END-0.6)/0.9);al=int(255*ta)
        for txt,f,c,y,sp in [("Hisar Universal",LORA(92),WHITE,820,4),("@hisaruniversal",POP(46),TURQ,970,2),("WhatsApp +27 65 510 4504",POP(44),GREEN,1050,1)]:
            w=spw(d,txt,f,sp);spaced(d,txt,f,(W-w)/2,y,c+(al,),sp)
        im=Image.alpha_composite(im,lay)
    arr=np.asarray(im.convert('RGB')).astype('float32')
    arr*=ease(t/1.5)*(1-ease((t-(DUR-0.6))/0.6))   # fade in from black, fade out to black
    return Image.fromarray(arr.clip(0,255).astype('uint8'),'RGB')
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t",str(DUR),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
for n in range(int(DUR*FPS)):p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();p.wait();print('exit',p.returncode,'dur',DUR)
