from PIL import Image,ImageDraw,ImageFont
import sys
f=lambda t:ImageFont.truetype('/home/user/shorts-ia/truco3d/canal/marca/fuentes/Mont800.ttf',t)
I=[('A. La T es una espada','o_t_p.png','o_t_b.png'),('B. Mesa de verdad','o_m_p.png','o_m_t.png'),('C. Pixel','px_p.png','px_b.png'),('D. Fileteado porteño','o_fi_p.png','o_fi_b.png')]
L=Image.new('RGB',(1800,4*560),'white'); d=ImageDraw.Draw(L)
for k,(n,p,b) in enumerate(I):
    y=560*k; d.text((40,y+24),n,font=f(40),fill='#111'); b=Image.open(b).convert('RGB'); p=Image.open(p).convert('RGB'); L.paste(b.resize((1720,285),1),(40,y+88))
    x=40
    for t in (150,88,48,32):
        m=Image.new('L',(t*4,t*4),0); ImageDraw.Draw(m).ellipse((0,0,t*4-1,t*4-1),fill=255); L.paste(p.resize((t,t),1),(x,y+390),m.resize((t,t),1)); x+=t+24
    d.text((x+40,y+392),'En el celu',font=f(22),fill='#777'); L.paste(b.crop((507,0,2053,424)).resize((440,121),1),(x+40,y+424))
L.save('/tmp/k/lam.png')
