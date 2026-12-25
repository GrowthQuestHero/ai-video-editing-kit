# MINT CANVAS graphics library (from Day 4, 9 Dec 2026): drawing helpers + animated elements.
# All sizes are in 1080p units and scaled by S (S=1.0 -> 1920x1080, S=2.0 -> 4K).
# Fonts are loaded from ../fonts next to this folder. Colours: change the constants below to restyle everything.
import math, re, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
S = 1.0                      # 1.0 = 1080p, 2.0 = 4K
FPS = 30
def W(): return int(1920*S)
def H(): return int(1080*S)
def P(v): return int(round(v*S))
import os
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts") + os.sep; IF = FD
CANVAS=(0xEE,0xF4,0xF3); TINT=(0xD6,0xE6,0xE4); INK=(0x1E,0x23,0x26); MUTED=(0x8A,0x95,0x99)
ORANGE=(0xE2,0x66,0x2A); MAROON=(0x74,0x29,0x3D); TAN=(0xB9,0x8A,0x5A); WHITE=(255,255,255)
MINT=(0xBF,0xE3,0xDC); PEACH=(0xF8,0xD2,0xB8); BUTTER=(0xF6,0xE6,0xA8); ROSE=(0xF2,0xC4,0xC8); LAV=(0xD8,0xD0,0xF2)
_fc = {}
def _f(path, s):
    k=(path,P(s))
    if k not in _fc: _fc[k]=ImageFont.truetype(path,P(s))
    return _fc[k]
def serif(s): return _f(FD+"InstrumentSerif-Regular.ttf", s)
def serifi(s): return _f(FD+"InstrumentSerif-Italic.ttf", s)
def inter(s, w="Bold"): return _f(IF+f"Inter-{w}.otf", s)

def ease(x):   # ease-out cubic
    x=min(1,max(0,x)); return 1-(1-x)**3
def eio(x):
    x=min(1,max(0,x)); return x*x*(3-2*x)

_cv=None
def canvas_bg():
    global _cv
    if _cv is None:
        w,h=W(),H(); im=Image.new("RGB",(w,h),CANVAS)
        g=Image.new("L",(w,h),0); ImageDraw.Draw(g).ellipse((w*0.05,h*-0.25,w*0.95,h*1.25),fill=180)
        g=g.filter(ImageFilter.GaussianBlur(P(250))); im.paste(Image.new("RGB",(w,h),WHITE),(0,0),g); _cv=im
    return _cv.copy()

def rgba(w,h): return Image.new("RGBA",(int(w),int(h)),(0,0,0,0))
def shadow_layer(im, box, r, blur=24, off=(0,12), alpha=0.28):
    l=Image.new("L",im.size,0)
    ImageDraw.Draw(l).rounded_rectangle((box[0]+P(off[0]),box[1]+P(off[1]),box[2]+P(off[0]),box[3]+P(off[1])),r,fill=int(alpha*255))
    l=l.filter(ImageFilter.GaussianBlur(P(blur)))
    sh=Image.new("RGBA",im.size,INK+(0,)); sh.putalpha(l); return Image.alpha_composite(im, sh)

def card_img(w, h, r=20, fill=WHITE, pad=40, sh=True):
    """RGBA image of a rounded card with soft shadow; returns (img, offset) where offset = card origin inside img"""
    pp=P(pad); im=rgba(w+2*pp, h+2*pp)
    if sh: im=shadow_layer(im,(pp,pp,pp+w,pp+h),r)
    ImageDraw.Draw(im).rounded_rectangle((pp,pp,pp+w,pp+h),r,fill=fill+(255,) if len(fill)==3 else fill)
    return im, pp

def parts_of(text, size=54, col=WHITE, acc=ORANGE, accsize=None):
    """'I let *Claude* edit' -> list of (word, font, colour)"""
    accsize=accsize or size*1.32; out=[]
    for tok in re.split(r"(\*[^*]+\*)", text):
        if not tok: continue
        if tok.startswith("*"): out.append((tok[1:-1], serifi(accsize), acc))
        else: out.append((tok, inter(size), col))
    return out
def tw(parts):
    d=ImageDraw.Draw(rgba(1,1)); return sum(d.textlength(t,font=f) for t,f,c in parts)
def wrap(parts, maxw):
    # split each part into words, greedy wrap
    words=[]
    for t,f,c in parts:
        for i,wd in enumerate(re.split(r"(\s+)", t)):
            if wd: words.append((wd,f,c))
    lines=[[]]; d=ImageDraw.Draw(rgba(1,1)); cur=0
    for wd,f,c in words:
        w=d.textlength(wd,font=f)
        if wd.isspace():
            if lines[-1]: lines[-1].append((wd,f,c)); cur+=w
            continue
        if cur+w>maxw and lines[-1]:
            while lines[-1] and lines[-1][-1][0].isspace(): lines[-1].pop()
            lines.append([]); cur=0
        lines[-1].append((wd,f,c)); cur+=w
    return lines

def caption_img(text, maxw=480, align="right", size=54, col=WHITE, shadow=True):
    lines=wrap(parts_of(text,size,col), P(maxw))
    lh=P(size*1.28); widths=[tw(l) for l in lines]; w=int(max(widths))+P(60); h=lh*len(lines)+P(50)
    im=rgba(w,h); d=ImageDraw.Draw(im); m=Image.new("L",im.size,0); md=ImageDraw.Draw(m)
    for i,l in enumerate(lines):
        x = (w-P(30)-widths[i]) if align=="right" else (P(30) if align=="left" else (w-widths[i])/2)
        y=P(20)+lh*(i+1)-P(size*0.3)
        for t,f,c in l:
            sw=P(1.2) if "Serif" in f.path else 0
            md.text((x,y+P(3)),t,font=f,fill=235,anchor="ls",stroke_width=P(3)); d.text((x,y),t,font=f,fill=c+(255,),anchor="ls",stroke_width=sw,stroke_fill=c+(255,)); x+=d.textlength(t,font=f)
    if shadow:
        m=m.filter(ImageFilter.GaussianBlur(P(10))); sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.putalpha(m)
        im=Image.alpha_composite(sh,im)
    return im

def pill_img(text, size=30, fill=WHITE, col=INK, dot=None, pad=(26,14), acc=ORANGE):
    parts=parts_of(text,size,col,acc,size*1.3); w=tw(parts); h=P(size*1.9)
    dx=P(size*0.9) if dot else 0
    pw=int(w+2*P(pad[0])+dx); im,o=card_img(pw,h,h//2,fill)
    d=ImageDraw.Draw(im); x=o+P(pad[0]); cy=o+h/2
    if dot: d.ellipse((x,cy-P(size*0.22),x+P(size*0.44),cy+P(size*0.22)),fill=dot); x+=dx
    for t,f,c in parts:
        d.text((x,cy+P(size*0.36)),t,font=f,fill=c,anchor="ls"); x+=d.textlength(t,font=f)
    return im, o

def tag_img(text, col, size=24):
    f=inter(size,"Bold"); d=ImageDraw.Draw(rgba(1,1)); w=int(d.textlength(text,font=f))+P(40); h=P(size*1.8)
    im=rgba(w,h); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=col+(255,))
    d.text((w/2,h/2),text,font=f,fill=WHITE,anchor="mm"); return im

def number_card(big, unit, label, w=400, h=300, bigsize=190, bigcol=ORANGE):
    im,o=card_img(w,h,P(20)); d=ImageDraw.Draw(im)
    x=o+P(36); y=o+P(36)+P(bigsize*0.82)
    d.text((x,y),big,font=serif(bigsize),fill=bigcol,anchor="ls")
    if unit: d.text((x+d.textlength(big,font=serif(bigsize))+P(14),y),unit,font=serif(bigsize*0.38),fill=INK,anchor="ls")
    d.line((x,y+P(28),o+P(w)-P(36),y+P(28)),fill=TAN,width=max(2,P(2)))
    d.text((x,y+P(70)),label,font=inter(23,"Medium"),fill=INK,anchor="ls")
    return im,o

def round_mask(w,h,r):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); return m

def framed(img, r=20, border=5, bcol=WHITE, sh=True):
    """video/screen tile with white border + shadow as RGBA; returns (im, o)"""
    w,h=img.size; b=P(border); pp=P(40); im=rgba(w+2*b+2*pp,h+2*b+2*pp)
    if sh: im=shadow_layer(im,(pp,pp,pp+w+2*b,pp+h+2*b),r+b)
    d=ImageDraw.Draw(im); d.rounded_rectangle((pp,pp,pp+w+2*b,pp+h+2*b),r+b,fill=bcol+(255,))
    t=img.convert("RGBA"); t.putalpha(round_mask(w,h,r)); im.alpha_composite(t,(pp+b,pp+b))
    return im, pp+b

def fast_blur(img, k=12):
    w,h=img.size; return img.resize((max(1,w//k),max(1,h//k)),Image.BILINEAR).resize((w,h),Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))

def squircle(size,col,glyph,num,active=False,done=False,alert=False):
    s=int(size); im=rgba(s+P(40),s+P(40)); o=P(20)
    sh=Image.new("L",im.size,0); ImageDraw.Draw(sh).rounded_rectangle((o+P(5),o+P(15),o+s-P(5),o+s+P(10)),int(s*0.3),fill=90); sh=sh.filter(ImageFilter.GaussianBlur(P(12)))
    shl=Image.new("RGBA",im.size,INK+(0,)); shl.putalpha(sh); im=Image.alpha_composite(im,shl)
    base=col if active else tuple(int(c*0.55+238*0.45) for c in col)
    tile=Image.new("RGBA",(s,s)); td=ImageDraw.Draw(tile)
    for yy in range(s):
        k=yy/s; c=tuple(min(255,int(v*(1.12-0.22*k))) for v in base); td.line((0,yy,s,yy),fill=c+(255,))
    m=round_mask(s,s,int(s*0.3))
    hl=Image.new("L",(s,s),0); ImageDraw.Draw(hl).ellipse((s*0.08,-s*0.5,s*0.92,s*0.42),fill=70); hl=hl.filter(ImageFilter.GaussianBlur(s*0.06))
    tile.paste(Image.new("RGBA",(s,s),(255,255,255,255)),(0,0),ImageChops.multiply(hl,m))
    tile.putalpha(m); im.alpha_composite(tile,(o,o))
    d=ImageDraw.Draw(im); cx=o+s/2; cy=o+s/2; u=s/10; wc=(255,255,255,255); lw=max(2,int(u*0.55))
    if glyph=="bubble":
        d.rounded_rectangle((cx-3.2*u,cy-2.6*u,cx+3.2*u,cy+1.6*u),int(u*1.2),outline=wc,width=lw); d.polygon([(cx-1.6*u,cy+1.5*u),(cx-2.4*u,cy+3.0*u),(cx-0.4*u,cy+1.5*u)],fill=wc)
        for i,l in enumerate((2.2,1.6,1.0)): d.line((cx-2.0*u,cy-1.4*u+i*1.1*u,cx-2.0*u+l*1.8*u,cy-1.4*u+i*1.1*u),fill=wc,width=lw)
    elif glyph=="scissors":
        for sy in (-1,1): d.ellipse((cx-3.2*u,cy+sy*1.6*u-1.0*u,cx-1.2*u,cy+sy*1.6*u+1.0*u),outline=wc,width=lw)
        d.line((cx-1.4*u,cy-1.0*u,cx+3.0*u,cy+1.8*u),fill=wc,width=lw); d.line((cx-1.4*u,cy+1.0*u,cx+3.0*u,cy-1.8*u),fill=wc,width=lw)
    elif glyph=="play":
        d.rounded_rectangle((cx-3.2*u,cy-2.4*u,cx+3.2*u,cy+2.4*u),int(u*0.8),outline=wc,width=lw); d.polygon([(cx-0.9*u,cy-1.3*u),(cx-0.9*u,cy+1.3*u),(cx+1.4*u,cy)],fill=wc)
    elif glyph=="alert":
        d.rounded_rectangle((cx-3.2*u,cy-2.6*u,cx+3.2*u,cy+1.6*u),int(u*1.2),outline=wc,width=lw); d.polygon([(cx+0.6*u,cy+1.5*u),(cx+1.8*u,cy+3.0*u),(cx+2.0*u,cy+1.5*u)],fill=wc)
        d.line((cx,cy-1.7*u,cx,cy-0.1*u),fill=wc,width=int(lw*1.3)); d.ellipse((cx-0.45*u,cy+0.35*u,cx+0.45*u,cy+1.25*u),fill=wc)
    elif glyph=="4k":
        d.text((cx,cy+0.2*u),"4K",font=inter(s*0.34/S,"Bold"),fill=wc,anchor="mm")
    elif glyph=="timeline":
        d.rounded_rectangle((cx-3.4*u,cy-2.6*u,cx+3.4*u,cy+2.6*u),int(u*0.8),outline=wc,width=lw)
        for i,(a,b) in enumerate(((-2.6,0.4),(-1.6,2.6),(-2.6,1.2))):
            yy=cy-1.2*u+i*1.2*u; d.rounded_rectangle((cx+a*u,yy-0.35*u,cx+b*u,yy+0.35*u),int(0.3*u),fill=wc)
        d.line((cx+0.9*u,cy-2.6*u,cx+0.9*u,cy+2.6*u),fill=ORANGE+(255,),width=lw)
    elif glyph=="folder":
        d.rounded_rectangle((cx-3.2*u,cy-1.8*u,cx+3.2*u,cy+2.4*u),int(u*0.6),outline=wc,width=lw); d.line((cx-3.2*u,cy-1.0*u,cx-0.4*u,cy-1.0*u),fill=wc,width=lw)
    elif glyph=="comment":
        d.rounded_rectangle((cx-3.2*u,cy-2.6*u,cx+3.2*u,cy+1.6*u),int(u*1.2),outline=wc,width=lw); d.polygon([(cx-1.6*u,cy+1.5*u),(cx-2.4*u,cy+3.0*u),(cx-0.4*u,cy+1.5*u)],fill=wc)
        for k in (-1.4,0,1.4): d.ellipse((cx+k*u-0.45*u,cy-0.95*u,cx+k*u+0.45*u,cy-0.05*u),fill=wc)
    if num is not None:
        bx,by=o-P(3),o-P(3); br=int(s*0.15)
        d.ellipse((bx,by,bx+2*br,by+2*br),fill=TAN+(255,)); d.ellipse((bx+P(3),by+P(3),bx+2*br-P(3),by+2*br-P(3)),fill=WHITE+(255,))
        d.text((bx+br,by+br),str(num),font=inter(br*1.1/S,"Bold"),fill=INK+(255,),anchor="mm")
    if alert or done:
        br=int(s*0.15); ex,ey=o+s-br*1.3,o-P(3); colb=MAROON if alert else INK
        d.ellipse((ex,ey,ex+2*br,ey+2*br),fill=colb+(255,))
        if alert: d.text((ex+br,ey+br),"!",font=inter(br*1.3/S,"Bold"),fill=WHITE+(255,),anchor="mm")
        else: d.line((ex+br*0.55,ey+br*1.05,ex+br*0.9,ey+br*1.4,ex+br*1.5,ey+br*0.65),fill=WHITE+(255,),width=max(2,br//5))
    return im

# ---------------- animated elements ----------------
class El:
    """static RGBA image placed at (x,y) [1080p units, top-left of image incl. padding offset 'o' subtracted]"""
    def __init__(s, img, x, y, t0=0.0, t1=None, anim="pop", o=0, fo=0.18, z=0):
        s.img=img; s.x=P(x)-o; s.y=P(y)-o; s.t0=t0; s.t1=t1; s.anim=anim; s.fo=fo; s.z=z
    def draw(s, fr, t, T):
        if t<s.t0: return
        t1=T if s.t1 is None else s.t1
        if t>t1: return
        a=1.0; dx=dy=0; sc=1.0; k=(t-s.t0)/0.32
        if s.anim=="pop":
            if k<1:
                e=ease(k); sc=0.82+0.18*e+0.06*math.sin(math.pi*min(1,k*1.0))
                a=min(1,k*2.5)
        elif s.anim=="slide":
            if k<1: e=ease(k); dy=P(36)*(1-e); a=e
        elif s.anim=="slidel":
            if k<1: e=ease(k); dx=-P(60)*(1-e); a=e
        elif s.anim=="slider":
            if k<1: e=ease(k); dx=P(60)*(1-e); a=e
        elif s.anim=="fade":
            if k<1: a=ease(k)
        if s.t1 is not None or True:
            if t1-t<s.fo and t1<T-0.01: a*=max(0,(t1-t)/s.fo)
        paste(fr, s.img, s.x+dx, s.y+dy, a, sc)

def paste(fr, img, x, y, a=1.0, sc=1.0):
    if a<=0.01: return
    if abs(sc-1)>0.004:
        w,h=img.size; nw,nh=max(1,int(w*sc)),max(1,int(h*sc)); im=img.resize((nw,nh),Image.BILINEAR)
        x=int(x+(w-nw)/2); y=int(y+(h-nh)/2)
    else: im=img
    if a<0.999:
        al=im.getchannel("A").point(lambda v: int(v*a)); fr.paste(im,(int(x),int(y)),al)
    else: fr.paste(im,(int(x),int(y)),im)

class Dyn:
    def __init__(s, fn, t0=0.0, t1=None, z=0): s.fn=fn; s.t0=t0; s.t1=t1; s.z=z
    def draw(s, fr, t, T, ctx=None):
        t1=T if s.t1 is None else s.t1
        if s.t0<=t<=t1: s.fn(fr, t, ctx)

# ---------------- video readers ----------------
class Reader:
    def __init__(s, path, size=None, ss=0.0, loop=False, vf_extra=None):
        s.path=path; s.size=size; s.ss=ss; s.loop=loop; s.vf_extra=vf_extra; s.p=None; s.last=None; s._open()
    def _probe(s):
        o=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",s.path],capture_output=True,text=True).stdout.strip().split(",")
        return int(o[0]),int(o[1])
    def _open(s):
        if s.size is None: s.size=s._probe()
        w,h=s.size; vf=f"scale={w}:{h}:flags=bilinear,format=rgb24"
        if s.vf_extra: vf=s.vf_extra+","+vf
        s.p=subprocess.Popen(["ffmpeg","-v","error","-nostdin","-ss",str(s.ss),"-i",s.path,"-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=10**8)
    def next(s):
        w,h=s.size; n=w*h*3; b=s.p.stdout.read(n)
        if len(b)<n:
            if s.loop and s.last is not None:
                s.p.kill(); s.ss=0.0; s._open(); b=s.p.stdout.read(n)
                if len(b)<n: return s.last
            else:
                return s.last if s.last is not None else Image.new("RGB",(w,h),(0,0,0))
        s.last=Image.frombuffer("RGB",(w,h),b,"raw","RGB",0,1); return s.last
    def close(s):
        try: s.p.kill()
        except Exception: pass


# ---------------- static builders added for the library ----------------
def headline(text, size=64, col=INK, acc=ORANGE, maxw=1300):
    """serif heading, *one word* in orange italic"""
    parts=parts_of(text,size,col,acc,size*1.08)
    parts=[(t,serif(size) if f.path.endswith("Bold.otf") else f,c) for t,f,c in parts]
    lines=wrap(parts,P(maxw)); lh=P(size*1.15); widths=[tw(l) for l in lines]
    im=rgba(max(widths)+P(20),lh*len(lines)+P(30)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        x=(im.width-widths[i])/2; y=lh*(i+1)-P(size*0.2)
        for t,f,c in l: d.text((x,y),t,font=f,fill=c,anchor="ls"); x+=d.textlength(t,font=f)
    return im

def check_list(title, items, w=420, size=27, done=None, grey=False):
    """card with rows; done = number of rows ticked; grey=True for the 'but...' state"""
    rh=P(size*1.9); h=P(90)+rh*len(items)+P(20); im,o=card_img(P(w),h,P(20),fill=(WHITE if not grey else (0xE4,0xE8,0xE8)))
    d=ImageDraw.Draw(im); x=o+P(30)
    d.text((x,o+P(62)),title,font=serif(40),fill=INK if not grey else MUTED,anchor="ls")
    for i,it in enumerate(items):
        y=o+P(90)+rh*i+rh/2; on=done is not None and i<done
        cc=(ORANGE if on else (0xDD,0xE3,0xE3)) if not grey else (0xC8,0xCE,0xCE)
        d.ellipse((x,y-P(14),x+P(28),y+P(14)),fill=cc)
        if on: d.line((x+P(7),y,x+P(12),y+P(6),x+P(21),y-P(6)),fill=WHITE,width=P(4))
        d.text((x+P(46),y+P(10)),it,font=inter(size*0.92,"Medium"),fill=(INK if not grey else MUTED),anchor="ls")
    return im,o

def chapter_card(part, title):
    """full-frame chapter card: orange PART tag + serif title + tan rule"""
    im=canvas_bg().convert("RGBA"); tg=tag_img(part,ORANGE,26); hl=headline(title,92,maxw=1500)
    im.alpha_composite(tg,(W()//2-tg.width//2,P(380))); im.alpha_composite(hl,(W()//2-hl.width//2,P(450)))
    d=ImageDraw.Draw(im); yy=P(470)+hl.height+P(20); d.line((W()//2-P(60),yy,W()//2+P(60),yy),fill=TAN,width=P(3))
    return im.convert("RGB")

def face_card(face_img, label="DAY 4/30"):
    """right-side face card (230x345 at 1080p) with white border + DAY pill under it; returns RGBA"""
    fw,fh=P(230),P(345); im,o=framed(face_img.convert("RGB").resize((fw,fh)),r=P(24),border=3)
    pl,po=pill_img(label,17,dot=ORANGE); out=rgba(im.width,im.height+pl.height); out.alpha_composite(im,(0,0))
    out.alpha_composite(pl,(im.width//2-pl.width//2,o+fh+P(14)-po+o)); return out

def orange_box(fr, rect, label=None, width=5):
    """orange rounded box around something on screen (+ optional white pill label under it)"""
    d=ImageDraw.Draw(fr); d.rounded_rectangle(rect,P(12),outline=ORANGE,width=P(width))
    if label:
        pl,o=pill_img(label,22); x=(rect[0]+rect[2])/2-pl.width/2; fr.paste(pl,(int(x),int(rect[3]+P(14)-o)),pl)

def strike(fr, x0, y0, x1, y1, col=MAROON, width=10):
    """maroon strike-through line (mistakes / 'never')"""
    ImageDraw.Draw(fr).line((x0,y0,x1,y1),fill=col,width=P(width))
