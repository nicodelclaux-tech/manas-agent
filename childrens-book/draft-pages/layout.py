import sys, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=sys.argv[1]
pages={
 "00-cover.png":("Summer at Manás","A story about four cousins, one shaggy pony, and a lot of helping", True),
 "01-arrival.png":("Every summer the lane gets bumpier, the cliffs get taller… and Zipi and Zape race the car the whole way.","“You’re here!” shouts Tía Elsa.", False),
 "03-morning-jobs.png":("Before anyone rides, there are jobs to do: straw, hay, water — and breakfast for the hens.","At Manás, everyone helps.", False),
 "07-pony-bath.png":("Bath day! Elvis stands very still… until he SHAKES.","Now everyone is clean. Especially us.", False),
 "09-pony-games.png":("Pony games: weave the cones, jump the poles — and catch Zape, who has stolen a cone again.","At Manás, everyone helps. (Except Zape.)", False),
 "12-open-day.png":("Open Day! Carla rides Sandy all by herself — well, almost by herself.","And everyone cheers, because at Manás, everyone helps.", False),
}
fb="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; fr="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
def F(p,s): return ImageFont.truetype(p,s)
out=os.path.join(D,"mockups"); os.makedirs(out,exist_ok=True)
for fn,(t1,t2,cover) in pages.items():
    p=os.path.join(D,fn)
    if not os.path.exists(p): continue
    im=Image.open(p).convert("RGB").resize((1600,1600),Image.LANCZOS)
    d=ImageDraw.Draw(im,"RGBA")
    if cover:
        f1=F(fb,130); f2=F(fr,44)
        w2=d.textlength(t2,font=f2); d.rounded_rectangle(((1600-w2)/2-30,238,(1600+w2)/2+30,310),radius=36,fill=(255,253,245,235))
        for f,t,y in ((f1,t1,90),):
            w=d.textlength(t,font=f); x=(1600-w)/2
            for dx in range(-6,7,3):
                for dy in range(-6,7,3): d.text((x+dx,y+dy),t,font=f,fill=(255,255,255,255))
            d.text((x,y),t,font=f,fill=(196,30,40))
        d.text(((1600-w2)/2,250),t2,font=f2,fill=(40,40,40))
    else:
        f1=F(fr,46); f2=F(fb,46)
        lines=textwrap.wrap(t1,52)+[""]+textwrap.wrap(t2,52)
        h=len(lines)*60+60
        d.rounded_rectangle((60,50,1540,50+h),radius=36,fill=(255,253,245,225))
        y=80
        for i,l in enumerate(lines):
            f=f2 if i>len(textwrap.wrap(t1,52)) else f1
            d.text((100,y),l,font=f,fill=(45,40,35)); y+=60
    im.save(os.path.join(out,fn.replace(".png",".jpg")),quality=88)
    print("ok",fn)
