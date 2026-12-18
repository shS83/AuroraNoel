"""Rebuild the bundled texture atlases. Run from the project directory."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math as m,random,numpy as np
from pathlib import Path
random.seed(457)
u=random.uniform
P=Path('assets')
def lettering():
    font=ImageFont.truetype(str(P/'PlayfairDisplay_700Bold.ttf'),212)
    a=Image.new('L',(2400,600))
    text="HYVÄÄ JOULUA"
    widths=[font.getlength(c)+17 for c in text]
    x=-sum(widths)/2
    for c,w in zip(text,widths):
        angle=(x+w/2)/1980
        tile=Image.new('L',(400,400))
        ImageDraw.Draw(tile).text((200,278),c,font=font,fill=255,anchor='ms')
        tile=tile.rotate(-m.degrees(angle),Image.Resampling.BICUBIC)
        a.paste(255,(round(1000+1980*m.sin(angle)),round(-50+1980*(1-m.cos(angle)))),tile)
        x+=w
    a=a.crop((0,0,2400,600))
    b=a.filter(ImageFilter.GaussianBlur(5))
    a=Image.merge('RGB',(a,b,a.filter(ImageFilter.GaussianBlur(24))))
    a.resize((1800,450),Image.Resampling.LANCZOS).save(P/'gold.png')
    sign=Image.new('RGB',(768,332),'#764126')
    pixels=np.array(sign).astype(float)
    rr=np.random.default_rng(42)
    pixels+=rr.normal(0,7,(332,1,1))+rr.normal(0,6,(332,768,1))
    sign=Image.fromarray(pixels.clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(sign)
    d.rounded_rectangle((14,14,753,317),24,outline='#deb67d',width=5)
    for y,t,s in [(92,'Jouluterveisin',75),(213,'Santeri  •  2026',82)]:
        d.text((384,y),t,font=ImageFont.truetype(str(P/'PlayfairDisplay_700Bold.ttf'),s),anchor='mm',fill='#ffebba')
    sign.save(P/'sign.png')
def twig():
    a=Image.new('RGBA',(512,1024))
    d=ImageDraw.Draw(a)
    def shoot(x,y,X,Y,r):
        d.line((x,y,X,Y),fill='#684931',width=int(9*r))
        ang=m.atan2(Y-y,X-x)
        for i in range(210):
            t=i/210
            p=x+(X-x)*t
            q=y+(Y-y)*t
            j=ang+u(.22,1.35)*random.choice([-1,1])
            l=r*u(45,103)*(1-.66*t**5)
            v=u(.44,1.15)*(.78+.22*t)
            d.line((p,q,p+l*m.cos(j),q+l*m.sin(j)),fill=(int(49*v),int(124*v),int(79*v)),width=random.randrange(3,7))
    for k in range(9):
        for s in [-1,1]:
            shoot(256,978-k*88,256+s*(180-k*12),755-k*88+u(-40,40),.78)
    shoot(256,1023,256,52,1)
    a.resize((256,512),Image.Resampling.LANCZOS).save(P/'fir.png')
lettering()
twig()
