"""Generate a custom greeble / normal height and roughness channel atlas. No source images."""
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
import random,math
base=Path(__file__).parent
def atlas(seed,file,style):
    # R albedo grey, G mechanical height, B roughness and grime.
    rnd=random.Random(seed)
    I=rnd.randint
    f=rnd.random
    s=4096
    a=Image.new('RGB',(s,s),(35,72,205))
    d=ImageDraw.Draw(a)
    def box(x,y,r,t,c,o=None,w=1):
        if r<x or t<y:return
        d.rectangle([int(x),int(y),int(r),int(t)],fill=c,outline=o,width=w)
    def drawpanel(x,y,r,t,depth=0):
        dx,dy=r-x,t-y
        if dy>170 and dx>170 and depth<4 and f() < (.98 if style else .75):
            odd=dy>dx
            n=I(2,4 if style else 3)
            if odd:
                cuts=[y]+[int(y+k*dy/n)+(I(-1,1)*int(dy*.025)) for k in range(1,n)]+[t]
                for b,e in zip(cuts,cuts[1:]):drawpanel(x,b,r,e,depth+1)
            else:
                cuts=[x]+[int(x+k*dx/n)+(I(-1,1)*int(dx*.025)) for k in range(1,n)]+[r]
                for l,h in zip(cuts,cuts[1:]):drawpanel(l,y,h,t,depth+1)
            return
        c=I(113,190) if style else I(130,185)
        g=I(112,142)
        u=I(82,155)
        if f()<.12:c=int(c*.66)
        if f()<.06:c=int(c*1.3)
        if min(dx,dy)<12:box(x,y,r-2,t-2,(c,g,u));return
        w=I(2,5)
        k=min(I(2,21),int(min(dx,dy)/5))
        shape=[(x+w,y+k+w),(x+w+k,y+w),(r-w,y+w),(r-w,t-k-w),(r-w-k,t-w),(x+w,t-w)]
        d.polygon(shape,fill=(c,g,u),outline=(c-28,g-24,u+21),width=3)
        d.line(shape[:3],fill=(min(c+40,251),g+23,125),width=2)
        for i in range(2):
            for j in range(2):
                cx,cy=(x+w+8 if i==0 else r-w-8),(y+w+8 if j==0 else t-w-8)
                if min(dx,dy)>45:
                    d.ellipse((cx-3,cy-3,cx+3,cy+3),fill=(46,82,168))
                    d.ellipse((cx-1,cy-1,cx+1,cy+1),fill=(164,161,90))
        if f()<(.18 if style else .05) and min(dx,dy)>56:
            # Recessed louvers with functional surrounds
            l,b,p,q=x+17,y+16,r-17,t-16
            box(l-4,b-4,p+4,q+4,(76,94,u),(172,147,92),3)
            box(l,b,p,q,(27,72,212))
            if f()<.5:
                w=I(5,11)
                for k in range(l+3,p-4,w):box(k,b+2,k+w//2,q-2,(124,133,101))
            else:
                w=I(5,11)
                for k in range(b+3,q-4,w):box(l+2,k,p-2,k+w//2,(124,133,102))
        else:
            if f()<.45 and min(dx,dy)>80:
                l=x+I(15,25)
                b=y+I(12,25)
                w,h=I(17,35),I(7,16)
                box(l,b,l+w,b+h,(50,91,175),(c+18,149,84),2)
                box(l+5,b+4,l+10,b+6,(208,137,77))
                if f()<.43:
                    for i in range(4):
                        box(l,b+h+6+i*4,l+I(6,w),b+h+7+i*4,(224,135,71))
            if f()<(.78 if style else .34) and min(dx,dy)>96:
                # Lift-out hatch or trims
                p,q=I(x+18,x+dx//2-12),I(y+18,y+dy//2-10)
                l,h=I(x+dx//2+10,r-18),I(y+dy//2+10,t-18)
                cc=I(80,187)
                box(p-2,q-2,l+2,h+2,(46,86,185))
                box(p,q,l,h,(cc,I(145,173),I(76,176)),(cc+23,156,78),3)
                box(p+5,q+6,p+11,h-6,(cc-32,139,86))
                box(l-12,q+5,l-7,h-5,(cc-32,139,91))
                if f()<.45:
                    for i in range(q+8,h-14,18):
                        box(l-20,i,l-14,i+9,(61,112,134))
            if f()<.45 and min(dx,dy)>35:
                for k in range(x+17,r-15,18):
                    box(k,t-13,k+3,t-10,(85,102,170))
    # Irregular repeating plates, no sampling outside UV needed
    y=0
    while y<s:
        t=y+rnd.choice([208,288,320,448,576,672,832])
        if s-t<145:t=s
        x=0
        while x<s:
            r=x+rnd.choice([235,286,382,448,628,768])
            if s-r<140:r=s
            drawpanel(x,y,r,t)
            x=r
        y=t
    a.save(base/(file+'.png'),compress_level=5)
if __name__=='__main__':
    atlas(321,'plating',0)
    atlas(124,'exposed',1)