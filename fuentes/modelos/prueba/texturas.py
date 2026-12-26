# Prepara las texturas de Gemini (entrega 6): python texturas.py carpeta_dibujos carpeta_salida
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
I,O=sys.argv[1:3]
op=lambda n:Image.open(f'{I}/{n}.webp').convert('RGB')
def pbr(im,n,size,fz,rug,s=1.4):   # color, relieve (de la luminancia) y ORM
    im=im.resize((size,size),Image.LANCZOS);im.save(f'{O}/{n}_c.webp',quality=84,method=6)
    a=np.asarray(im.convert('L')).astype(float)/255;f=np.fft.fft2(a);k=np.fft.fftfreq(size);g=np.exp(-2*(np.pi*s)**2*(k[:,None]**2+k[None]**2));h=np.fft.ifft2(f*g).real
    lo=np.fft.ifft2(f*np.exp(-2*(np.pi*size/14)**2*(k[:,None]**2+k[None]**2))).real;h-=lo
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*fz;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*fz;q=np.stack([-dx,dy,np.ones_like(h)],-1);q/=np.linalg.norm(q,axis=2,keepdims=True)
    Image.fromarray(((q*.5+.5)*255).astype('u1')).save(f'{O}/{n}_n.webp',quality=82,method=6)
    ao=np.clip(1+h*2.2,.45,1);r=np.clip(rug-h*.35,.5,1);Image.fromarray((np.stack([ao,r,np.zeros_like(r)],-1)*255).astype('u1')).resize((size//2,size//2)).save(f'{O}/{n}_orm.webp',quality=80,method=6)
pbr(op('tejas_c'),'tejas',512,7,.95);pbr(op('tablas_c'),'tablas',1024,6,.9);pbr(op('ladrillo_c'),'ladrillo',512,6,.95);pbr(op('bloque_c'),'bloque',512,7,.92)
# pared del súper: la textura llena toda la altura (4,4 m) y abajo lleva un zócalo de pintura oscura
p=np.asarray(op('pared_super_c').resize((1024,1024))).astype(float);y=np.arange(1024)/1023;rg=np.random.default_rng(3)
e=np.cumsum(rg.normal(0,.25,1024));e-=np.linspace(e[0],e[-1],1024);e=np.clip(e,-3,3)/1024
z=1.15/4.4;k=(y[:,None]>1-z+e[None])[...,None];d=p*np.array([.36,.47,.46]);g=p.mean(2,keepdims=True);desc=(np.roll(g,300,1)>g.mean()+17);p2=np.where(k&~desc,d,p)
li=(abs(y[:,None]-(1-z))<.006)[...,None];p2=np.where(li,p*np.array([.22,.29,.28]),p2);p2*=(1-.35*np.clip((y-.93)/.07,0,1))[:,None,None]
pbr(Image.fromarray(np.clip(p2,0,255).astype('u1')),'paredsuper',1024,5,.85)
op('escaparate_bar').crop((14,0,2030,1024)).resize((1024,512),Image.LANCZOS).save(f'{O}/escaparate_bar.webp',quality=84,method=6)
op('ventanas').resize((1024,512),Image.LANCZOS).save(f'{O}/ventanas.webp',quality=86,method=6)
op('estantes_v2').save(f'{O}/estantes.webp',quality=82,method=6)
# lápidas: las dos de Gemini y dos más con la misma piedra; cada una se dibuja a 2:3 y se guarda en un cuarto del atlas
L=op('lapidas');A=Image.new('RGB',(1024,1024))
def piedra(c):   # alarga la piedra por espejo hasta 1024x1536
    a=np.asarray(c);return Image.fromarray(np.concatenate([a[1:301][::-1],a,a[-213:-1][::-1]]))
def grabar(c,t):
    a=np.asarray(c);b=np.concatenate([a[:310],a[:310][::-1]]+[a[:310],a[:94][::-1]]);b=np.concatenate([b[:310],a[720:1010],a[720:1010][::-1],b[:134]])[:1024];im=Image.fromarray(b[:,::-1]);m=Image.new('L',im.size,0);w=ImageDraw.Draw(m)
    for s,yy,tm in t:
        f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',tm);w.text(((1024-w.textlength(s,font=f))/2,yy),s,font=f,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(1.5));g=np.asarray(m).astype(float)/255;lz=np.roll(np.roll(g,5,0),4,1);x=np.asarray(im).astype(float);x=x*(1-.72*g[...,None])+45*np.clip(lz-g,0,1)[...,None];return Image.fromarray(np.clip(x,0,255).astype('u1'))
c0,c1=L.crop((0,0,1016,1024)).resize((1024,1024)),L.crop((1034,0,2048,1024)).resize((1024,1024))
T=[c0,c1,grabar(c0,[('EN PAZ',330,84),('J. PAREDES',455,128),('1920 - 1987',625,92)]),grabar(c1,[('FAMILIA',360,96),('ORTIZ',470,165),('1902 - 1976',660,92)])]
for i,t in enumerate(T):A.paste(piedra(t).resize((512,512),Image.LANCZOS),(i%2*512,i//2*512))
A.save(f'{O}/lapidas.webp',quality=84,method=6)
