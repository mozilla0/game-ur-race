# Packt die Rohbilder aus pflanzen.mjs auf zwei Bögen und macht aus den Himmelsfotos von Poly Haven (CC0) schmale Panoramen.
# Aufruf:  PROBEN=/pfad python3 werkzeug/fotos.py /pfad/zu/rohbildern texturen
# Im Ordner PROBEN liegen die Himmel als <name>/<name>_2k.hdr aus zuujis-cc0/polyhaven-hdris-pure-skies. Braucht numpy, scipy und Pillow.
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage
P=os.environ.get('PROBEN','proben');ROH,ZIEL=sys.argv[1:3]
def hdr(f): # Radiance RGBE, zeilenweise lauflängencodiert
    b=open(f,'rb').read();i=b.index(b'\n\n')+2;e=b.index(b'\n',i);_,h,_,w=b[i:e].split();h,w=int(h),int(w);p=e+1;o=np.empty((h,4,w),np.uint8)
    for y in range(h):
        p+=4
        for c in range(4):
            x=0
            while x<w:
                n=b[p]
                if n>128:o[y,c,x:x+n-128]=b[p+1];x+=n-128;p+=2
                else:o[y,c,x:x+n]=np.frombuffer(b,np.uint8,n,p+1);x+=n;p+=n+1
    o=o.astype(np.float32).transpose(0,2,1);return o[...,:3]*np.exp2(o[...,3:]-136)
def himmel(name,ziel,hell):
    c=hdr(f'{P}/{name}/{name}_2k.hdr');l=ndimage.gaussian_filter(c.sum(2),4,mode=('nearest','wrap'));y,x=np.unravel_index(l[:500].argmax(),(500,l.shape[1]))
    c=np.roll(c,1024-x,1)[:528];m=np.median(c[380:500].sum(2))/3;c=c*hell/m # Sonne in die Mitte, Horizont auf eine feste Helligkeit
    Image.fromarray((np.sqrt(np.clip(c/2.5,0,1))*255+.5).astype(np.uint8)).save(f'{ZIEL}/{ziel}.webp',quality=95,method=6);print(ziel,'Sonne auf',round(90-y/1024*180,1),'Grad')
def fuellen(a): # Farbe unter den durchsichtigen Stellen aus der Nachbarschaft, sonst gibt es Säume
    al=a[...,3:];f=a[...,:3]*al;r=np.zeros_like(f);g=np.zeros_like(al)
    for s in(1,4,16,64,256):
        F=ndimage.gaussian_filter(f,(s,s,0));G=ndimage.gaussian_filter(al,(s,s,0));w=(g<1e-3)&(G>1e-3);r=np.where(w,F/np.maximum(G,1e-6),r);g=np.where(w,1,g)
    return np.concatenate([np.where(al>.02,a[...,:3],r),al],2)
def lies(n,g):
    a=np.asarray(Image.open(f'{ROH}/{n}.png').convert('RGBA'),np.float32)/255;f=a.shape[1]//g[0];a=a.reshape(g[1],f,g[0],f,4)
    al=a[...,3:].mean((1,3));return np.concatenate([(a[...,:3]*a[...,3:]).sum((1,3))/np.maximum(a[...,3:].sum((1,3)),1e-6),al],2)
def sichere(a,n,q,**k):Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{ZIEL}/{n}.webp',quality=q,method=6,**k)
if __name__=='__main__':
    himmel('kloofendal_48d_partly_cloudy_puresky','himmel-schoen',.62);himmel('kloofendal_overcast_puresky','himmel-grau',.62)
    for art,z,q in(('farbe',1,82),('richtung',2,80)):
        g=(512//z,800//z);b=np.concatenate([np.concatenate([fuellen(lies(f'baum{i}{k}-{art}',g))for k in range(3)],1)for i in range(3)],0);gr=fuellen(lies('gras-'+art,(1024//z,384//z)))
        if art=='farbe':
            for a in(b,gr):a[...,3]=np.clip(a[...,3]*1.35,0,1)
            sichere(b,'tannen',q,alpha_quality=70);sichere(gr,'gras',q,alpha_quality=70)
        else:sichere(b[...,:3],'tannen-richtung',q);sichere(gr[...,:3],'gras-richtung',q)
