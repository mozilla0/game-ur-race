# Schneidet die Hupen, Glocken, Items und Signale im Ordner sounds aus CC0-Aufnahmen.
# Aufruf:  PROBEN=/pfad python3 werkzeug/klaenge.py sounds [name ...]
# Im Ordner PROBEN liegen Klone von sgossner/VSCO-2-CE und sfzinstruments/virtuosity_drums, dazu die Ordner esc (Clips aus ESC-50,
# nur jene mit CC0) und oga (Dateien von OpenGameArt). Herkunft siehe README. Braucht numpy, scipy und ffmpeg.
import sys,os,subprocess,numpy as np
from scipy import signal
SR=44100;P=os.environ.get('PROBEN','proben').rstrip('/')+'/';rng=np.random.default_rng(3)
VS=P+'VSCO-2-CE/';TR=VS+'Brass/Trumpet/';HO=VS+'Brass/F Horn/sus/MOHorn_sus_';PK=VS+'Percussion/Timpani/Timpani';VD=P+'virtuosity_drums/Samples/perc/close/'
def lade(f,a=0,e=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,np.float32).astype(float);return x[int(a*SR):None if e is None else int(e*SR)]
def an(x,s=.04,vor=.003):k=int(np.argmax(np.abs(x)>np.abs(x).max()*s));return x[max(0,k-int(vor*SR)):] # Stille am Anfang weg
def rate(x,r):n=int(len(x)/r);return np.interp(np.arange(n)*r,np.arange(len(x)),x if r<=1 else tief(x,min(20000,SR/2/r*.95)))
def filt(x,typ,f,o=2):return signal.sosfilt(signal.butter(o,f,typ,fs=SR,output='sos'),x)
tief=lambda x,f,o=4:filt(x,'lowpass',f,o)
hoch=lambda x,f,o=4:filt(x,'highpass',f,o)
def rand(x,ein=.002,aus=.05):
    x=x.copy();a,b=int(ein*SR),min(len(x),int(aus*SR));x[:a]*=np.linspace(0,1,a);x[-b:]*=.5+.5*np.cos(np.linspace(0,np.pi,b));return x
def mische(*t): # (Zeit, Pegel, Klang)
    y=np.zeros(max(int(s*SR)+len(x) for s,_,x in t))
    for s,g,x in t:i=int(s*SR);y[i:i+len(x)]+=g*x
    return y
norm=lambda x,p=1.:x*p/np.abs(x).max()
def hall(x,lang,anteil,hell=3500): # Raum oder Bergwand
    n=int(lang*SR);t=np.arange(n)/SR;ir=tief(rng.standard_normal(n)*np.exp(-t*6.9/lang),hell,2);ir[:int(.012*SR)]=0;w=signal.fftconvolve(x,ir);w*=anteil*np.sqrt((x**2).sum()/(w**2).sum());w[:len(x)]+=x;return w
def ton(f,von,nach,d,aus=.07,ein=.004):return rand(norm(rate(an(lade(f)),nach/von)[:int((d+aus)*SR)]),ein,aus)
TROMP=[('A2',220),('C3',261.6),('D#3',311.1),('G3',392),('A#3',466.2),('D4',587.3),('F4',698.5),('A4',880),('C5',1046.5)]
def trompete(hz,d,kurz=False,aus=.07):
    n,f=min(TROMP,key=lambda t:abs(np.log(t[1]/hz)));return ton(f'{TR}stac/Sum_SHTrumpet_stac_{n}_v3_rr2.wav'if kurz else f'{TR}sus/Sum_SHTrumpet_sus_{n}_v3_rr1.wav',f,hz,d,aus)
def horn(n,von,nach,d,aus=.12):return ton(HO+n+'_1.wav',von,nach,d,aus,.02)
pauke=lambda n,r=1:norm(rate(an(lade(f'{PK}{n}_Hit_v4_rr1_Sum.wav')),r)[:int(.9*SR)])
kuhglocke=lambda v,rr:norm(an(lade(f'{VD}cowbell/Cowbell1_Normal_v{v}_rr{rr}_Close.wav')))
esc=lambda n,a=0,e=None:lade(P+'esc/'+n+'.wav',a,e)
oga=lambda n,a=0,e=None:lade(P+'oga/'+n,a,e)
def treichel(r,rr,abstand): # grosse Schelle aus Blech: Kuhglocke tiefer gespielt, der Klöppel schlägt auf beiden Seiten an
    a=rate(kuhglocke(3,rr),r);b=rate(kuhglocke(2,rr+1),r*1.012);k=tief(rate(kuhglocke(3,rr),r*2.02),3000)
    return hall(rand(mische((0,1,a),(0,.25,k),(abstand,.55,b))[:int(1.5*SR)],.001,.8),.5,.18)
def martinshorn(hz,d): # ein langer Hupton, auf die beiden Töne des Schweizer Zweiklanghorns gestimmt
    x=hoch(esc('5-179865-A-43'),380);i=int(1.02*SR);x=norm(rate(x[i-int(.35*SR):i+int(.35*SR)],hz/502));n=int(d*SR);y=np.zeros(n+SR);u=int(.06*SR);s=len(x)-u;w=np.ones(len(x));w[:u]=np.linspace(0,1,u);w[-u:]=np.linspace(1,0,u);p=0
    while p<n:y[p:p+len(x)]+=(x*w)[:len(y)-p];p+=s
    return rand(y[:n],.02,.03)
def fanfare(m,l):return mische(*[t for i,k in enumerate(m)for t in[(i*.14,.8,trompete(392*k,l if i==len(m)-1 else .13,i<len(m)-1)),(i*.14+.004,.45,trompete(392*k/2,l if i==len(m)-1 else .13,i<len(m)-1))]])
def knall(a,r):return rand(tief(rate(an(oga('gunshots__22_Pistol.wav',a,a+.28),.2),r),4200,2),.0005,.12)
VOR=.12 # so lange läuft die Schlaufe in der Datei vor und nach, wie VORLAUF in index.html
def reihum(y):n=len(y);v=int(VOR*SR);return y[np.arange(-v,n+v)%n] # y schliesst nahtlos an sich selbst an
def schlaufe(x,d,u=.25): # d Sekunden, Anfang und Ende überblendet
    n,m=int(d*SR),int(u*SR);y=x[:n].copy();w=np.linspace(0,np.pi/2,m);y[:m]=x[:m]*np.sin(w)+x[n:n+m]*np.cos(w);return reihum(y)
def gleichlaut(x,t=.35): # Vorbeifahrten und Böen ausgleichen
    n=int(t*SR);return x/np.sqrt(signal.fftconvolve(x**2,np.hanning(n)/np.hanning(n).sum(),'same').clip(1e-9))
def takt(x,von,bis,u=.05): # beste Länge für einen laufenden Motor: Das Ende gleicht dem Anfang
    m=int(.3*SR);L=np.arange(int(von*SR),int(bis*SR));a=x[:m];c=signal.fftconvolve(x[L[0]:L[-1]+m],a[::-1],'valid');q=np.sqrt(np.convolve(x[L[0]:L[-1]+m]**2,np.ones(m),'valid'));i=int(np.argmax(c/q));return schlaufe(x,L[i]/SR,u)
def koerner(quellen,d,dichte,lang,streu): # viele kurze Stücke aus den lauten Stellen dicht übereinander gelegt
    n=int(d*SR);y=np.zeros(n);l=int(lang*SR);w=np.hanning(l*2)[l:];w[:60]*=np.linspace(0,1,60);T=[]
    for x in quellen:
        e=np.array([np.sqrt((x[i:i+l]**2).mean())for i in range(0,len(x)-2*l,l//4)]);T+=[(x,i*(l//4),e[i])for i in np.argsort(-e)[:len(e)//3]]
    for _ in range(int(d*dichte)):
        x,i,e=T[rng.integers(len(T))];k=rate(x[i:i+2*l],rng.uniform(1-streu,1+streu))[:l];k=k*w[:len(k)]/e*rng.uniform(.15,1)**2;y[(rng.integers(n)+np.arange(len(k)))%n]+=k
    return np.tanh(y/y.std()/4.5) # Spitzen bändigen
def pflaster(d,schlag): # Reifen schlagen auf jeden Stein, dazu das Abrollen
    n=int(d*SR);y=.14*gleichlaut(tief(oga('verkehr.ogg',28.5,28.5+d),900));u=1500;w=np.linspace(0,1,u);y[:u]*=w;y[-u:]*=w[::-1];st=norm(an(oga('stone01.ogg')));bo=norm(an(oga('moving-boulder__boulder_drop_0.ogg')))
    for i in range(int(d*schlag)):
        for x,g,f in((st,.8,1500),(bo,1.,420)):
            k=rand(tief(rate(x,rng.uniform(.5,.68)),f,2)[:int(.11*SR)],.002,.07);y[(int((i+rng.uniform(-.16,.16))/schlag*SR)+np.arange(len(k)))%n]+=k*g*rng.uniform(.45,1)
    return reihum(y)
K={
 # Rollen, Fahrtwind und fremde Motoren: laufen als Schlaufe
 'rollen':lambda:schlaufe(gleichlaut(hoch(oga('verkehr.ogg',28.5,33.5),120)),3.6),
 'kies':lambda:reihum(koerner([hoch(esc(n),180)for n in('4-218304-A-25','3-94344-A-25')]+[hoch(oga('gravel.ogg'),180)],3.4,150,.07,.22)),
 'pflaster':lambda:pflaster(3.,12),
 'fahrtwind':lambda:schlaufe(gleichlaut(hoch(esc('5-117773-A-16'),90),.6),4.),
 'diesel':lambda:takt(esc('5-243783-A-44',.2),2.2,3.8),
 'toeff':lambda:takt(hoch(esc('3-119455-A-44',.2),50),2.2,3.8),
 # Alp
 'treichel1':lambda:treichel(.31,1,.21),'treichel2':lambda:treichel(.38,3,.17),'treichel3':lambda:treichel(.47,5,.24),
 'glocke1':lambda:rand(norm(an(oga('bell-dingschimes__bell_ding3.wav')))[:int(1.5*SR)],.001,.5),'glocke2':lambda:rand(norm(an(oga('bell-dingschimes__bell_ding1.wav')))[:int(1.3*SR)],.001,.5),
 'alphorn':lambda:hall(mische((0,.8,horn('C3_v3',261.6,233.1,.27,.06)),(.28,.85,horn('C3_v3',261.6,349.2,.27,.06)),(.56,1,horn('D4_v1',587.3,466.2,1.05,.3))),1.4,.3,2600),
 # Hupen und Signale
 'horn0':lambda:rand(hoch(esc('2-54086-A-43',1.06,1.9),200),.004,.12),'horn1':lambda:rand(oga('bicycle-sounds__bicycle_sounds__bicycle_horn-1.wav'),.002,.05),
 'horn2':lambda:rand(hoch(esc('4-175855-A-43',.15,.75),330),.006,.15),'horn3':lambda:rand(rate(hoch(esc('5-179868-A-43',.02,.76),270),1.26),.006,.1),
 'passbus':lambda:hall(mische(*[(t,1,mische((0,.7,trompete(f,d)),(.006,.5,trompete(f*1.004,d,False,.09)),(.003,.35,trompete(f*2,d))))for t,f,d in[(0,392,.13),(.18,329.6,.13),(.36,392,.13),(.54,523.3,.62)]]),.6,.2),
 'sirene':lambda:hall(mische((0,1,martinshorn(554.4,.6)),(.6,1,martinshorn(415.3,.6))),.5,.2),
 'zughorn':lambda:hall(np.concatenate([rand(rate(filt(esc('3-243726-A-43',.15,1.5),'bandpass',[380,3800],4),r)[:int(d*SR)],.03,.08)for r,d in[(.86,.5),(.72,.95)]]),1.2,.3),
 'bahn':lambda:rand(norm(rate(an(oga('bell-dingschimes__bell_ding1.wav')),1.62))[:int(.75*SR)],.001,.3),
 'velo':lambda:rand(hoch(oga('rotating-bicycle-bell__bicycle-1.wav'),500),.002,.15),
 'start':lambda:mische((0,1,trompete(440,.26,True,.1)),(0,.8,rand(pauke(3),.001,.6))),
 'los':lambda:mische((0,1,trompete(880,.75,False,.2)),(0,.7,trompete(440,.75,False,.2)),(0,.9,pauke(4)),(.0,.35,rate(kuhglocke(3,2),.8)),(.16,.3,rate(kuhglocke(3,4),.8)),(.32,.3,rate(kuhglocke(3,6),.8))),
 'runde':lambda:fanfare([1,1.5],.35),'ziel':lambda:hall(fanfare([1,1.26,1.5,2,1.5,2],.85),.8,.2),
 'blitz':lambda:rand(oga('camera__photo.ogg',.1),.001,.05),
 'knall1':lambda:knall(.10,.72),'knall2':lambda:knall(.55,.62),'knall3':lambda:knall(.90,.8),
 # Bäume und Häuser
 'baumbruch':lambda:rand(mische((0,.8,norm(an(oga('impactwood14.flac')))),(.02,1,norm(an(oga('crack03.flac',0,1.6)))),(.10,.8,norm(an(oga('crack07.flac')))),(.45,.5,norm(rate(an(oga('crack04.flac',0,1.3)),.8)))),.001,.4),
 'baumfall':lambda:rand(hall(rand(mische((0,.55,norm(oga('rustle03.flac',.05,1.2))),(.12,1,norm(oga('chop-tree-fall.ogg',1.5,2.5))),(.14,.8,norm(tief(rate(an(oga('impactwood10.flac')),.55),900))),(.3,.4,norm(oga('rustle07.flac',.1,1.6)))),.03,.5),.9,.15,2600)[:int(2.8*SR)],.001,.5),
 'baumstoss':lambda:rand(mische((0,1,norm(tief(rate(an(oga('impactwood14.flac')),.75),2600))),(.05,.35,norm(oga('rustle13.flac',.2,1.4)))),.001,.4),
 # Items
 'kiste':lambda:rand(mische((0,.6,norm(an(lade(VD+'agogo/Agogo_Low_v2_rr1_Close.wav')))),(.09,.6,norm(an(lade(VD+'agogo/Agogo_High_v2_rr1_Close.wav')))),(.18,.5,rand(norm(an(lade(VD+'triangle/Triangle1_Hit_v2_rr1_Close.wav')))[:int(.8*SR)],.001,.5)))[:int(1.1*SR)],.001,.5),
 'turbo':lambda:mische((0,1,rand(norm(oga('rocket-launch__launch__launch__launch.wav',.95,2.5)),.03,.9)),(0,.55,rand(norm(rate(an(oga('moving-boulder__boulder_drop_0.ogg')),.7)),.001,.2))),
 'schild':lambda:rand(norm(an(lade(VD+'belltree/BellTree_Stroke_rr1_Close.wav')))[:int(1.6*SR)],.004,.7),
 'schildweg':lambda:rand(esc('3-203374-A-39',0,.75),.001,.2),
 'oel':lambda:mische((0,.9,rand(an(oga('40-cc0-water-splash-slime-sfx__water-splash-slime-sfx__slime_09.ogg')),.001,.1)),(.22,.5,rand(oga('40-cc0-water-splash-slime-sfx__water-splash-slime-sfx__slime_03.ogg'),.002,.1))),
 'kaese':lambda:mische((0,1,rand(norm(tief(oga('bowling-ball-rolling__qubodup-bowling-roll__qubodup-bowling-roll__qubodup-bowling_roll-nofadeout.ogg',0,1.5),2200)),.001,.7)),(0,.4,rate(pauke(2),1.1))),
 'nebel':lambda:rand(tief(rate(oga('steam-release-sounds__steam_hisses__steam_hisses_-_Marker_#1.wav',0,.9),.5),3800,2),.12,1.1),
}
SCHLAUFEN='rollen kies pflaster fahrtwind diesel toeff'.split()
def main():
    ziel=sys.argv[1]
    for n in sys.argv[2:]or K:
        x=np.asarray(K[n]());x=norm(x if n in SCHLAUFEN else hoch(x,45,2),.85)
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-codec:a','libmp3lame','-q:a','4',f'{ziel}/{n}.mp3'],input=x.astype('<f4').tobytes(),check=True);print(n,f'{len(x)/SR:.2f} s'+(f', Schlaufe {len(x)/SR-2*VOR:.5f} s'if n in SCHLAUFEN else ''))
main()
