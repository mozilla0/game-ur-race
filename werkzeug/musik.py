# Rechnet die Musikspuren im Ordner musik aus CC0-Instrumentenaufnahmen.
# Aufruf:  PROBEN=/pfad/zu/den/aufnahmen python3 werkzeug/musik.py musik gotthard klausen ...   oder   ... musik finale
# Autoradio: erst die Stücke rechnen, dann   ... musik radio stubete kehrenrock gelato nebelska klausen gotthard grimsel italien oberalp
# Im Ordner PROBEN liegen Klone von sgossner/VSCO-2-CE, sfzinstruments/virtuosity_drums, sfzinstruments/hungarian_zither,
# sfzinstruments/karoryfer.black-and-green-guitars und sfzinstruments/karoryfer.black-and-blue-basses. Braucht numpy, scipy, soundfile und ffmpeg.
# Die Stücke selbst stehen in stuecke.py.
import sys,os,glob,re,subprocess,numpy as np,soundfile as sf
from scipy import signal
from functools import lru_cache
SR=44100;M=os.environ.get('PROBEN','proben').rstrip('/')+'/';rng=np.random.default_rng(5)
NN={'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}
def midi(n):
    m=re.match(r'([a-gA-G])([#b]?)(-?\d)$',n);return NN[m[1].lower()]+(m[2]=='#')-(m[2]=='b')+12*(int(m[3])+1)
hz=lambda m:440*2**((m-69)/12)
@lru_cache(4000)
def lade(f):
    x,sr=sf.read(f,always_2d=True,dtype='float32');x=x[:int(sr*7)]
    if x.shape[1]>2:x=x[:,:2]
    if sr!=SR:x=signal.resample_poly(x,SR//300,sr//300,axis=0).astype('f4')
    p=np.abs(x).max(1);k=np.argmax(p>p.max()*.05);k=max(0,k-int(.002*SR));return x[k:]
def grund(x): # Grundton über Autokorrelation
    y=x[int(.12*SR):int(.12*SR)+16384].mean(1);
    if len(y)<4096:y=x[:16384].mean(1)
    n=len(y);y=y-y.mean();F=np.fft.rfft(y*np.hanning(n),2*n);a=np.fft.irfft(np.abs(F)**2)[:n];a/=a[0]+1e-9
    lo=SR//1800;hi=min(n-1,SR//30);b=a[lo:hi]/(1-np.arange(lo,hi)/n);m=b.max();k=lo
    for i in range(1,len(b)-1):
        if b[i]>.86*m and b[i]>=b[i-1] and b[i]>=b[i+1]:k=lo+i;break
    return SR/k
class Instr:
    def __init__(s,muster,rx,laut=.5):
        s.z={};off=[]
        fs=sorted(sum([glob.glob(M+m,recursive=True) for m in (muster if isinstance(muster,list) else [muster])],[]))
        for f in fs:
            m=re.search(rx,os.path.basename(f))
            if m:s.z.setdefault(midi(m[1]),[]).append(f)
        for n in list(s.z)[::3]:
            g=69+12*np.log2(grund(lade(s.z[n][0]))/440);off.append(round((g-n)/12))
        o=12*int(np.median(off));s.z={n+o:f for n,f in s.z.items()};s.laut=laut;s.rr=0;s.o=(o,off)
    def ton(s,m,d,rel=.06,an=0):
        n=min(s.z,key=lambda k:(abs(k-m),k));s.rr+=1;x=lade(s.z[n][s.rr%len(s.z[n])]);r=2**((m-n+getattr(s,'cent',0))/12)
        L=min(int((d+rel)*SR),int((len(x)-2)/r));t=np.arange(L)*r;i=t.astype(int);u=(t-i)[:,None].astype('f4');y=x[i]*(1-u)+x[i+1]*u
        R=min(int(rel*SR),L);e=np.ones(L,'f4');e[L-R:]=np.cos(np.linspace(0,np.pi/2,R))**2
        if an:A=min(int(an*SR),L);e[:A]*=np.linspace(0,1,A)
        y=y*e[:,None];p=np.sqrt((y[:SR//3]**2).mean())+1e-6;return y*min(.13/p,.95/(np.abs(y).max()+1e-6))
class Akkordeon: # berechnet: drei leicht verstimmte Zungen (Musette), dazu die tiefe Oktave
    laut=.5
    def ton(s,m,d,rel=.06,an=0):
        n=int((d+rel)*SR);t=np.arange(n)/SR;y=np.zeros(n)
        for c,g,o in((-9,.8,1),(0,1,1),(10,.75,1),(2,.45,.5)):
            f=hz(m)*o*2**(c/1200);ph=rng.random()*6.28
            for k in range(1,int(min(26,9500/f))+1):y+=g*np.sin(2*np.pi*f*k*t+ph*k)*(.55 if k%2==0 else 1)/k**.95*(1+.9*np.exp(-((f*k-1300)/700)**2))
        e=np.clip(t/max(an,.022),0,1)**.7*np.clip((n/SR-t)/rel,0,1)*(.86+.14*np.exp(-t*5));y=y*e+.02*rng.standard_normal(n)*np.exp(-t*90);return(y/(np.sqrt((y**2).mean())+1e-6)*.1)[:,None].astype('f4')
class Zupf: # berechnet: angezupfte Saiten nach Karplus und Strong. Die Mandoline hat Doppelsaiten und spielt lange Töne als Tremolo
    laut=.5
    def __init__(s,art):s.art=art;s.k={}
    def saite(s,f,sek,hell):
        N=SR/f;n=int(sek*SR);x=np.zeros(n);L=int(N-.5);b=rng.uniform(-1,1,L);b=np.convolve(b,np.ones(max(1,int(3/hell)))/max(1,int(3/hell)),'same');q=int(L*.13)+1;b=b-np.roll(b,q);x[:L]=b
        fr=N-.5-L;a=(1-fr)/(1+fr);g=.5*(.9988 if s.art!='mandoline' else .9965)**(110/f*2);ein=np.zeros(L+2);ein[:]=1
        c=np.zeros(L+3);c[0]=1;return signal.lfilter([1.],np.r_[1,np.zeros(L-1),-g*(1-fr),-g,-g*fr],x) # Tiefpass und gebrochene Verzögerung in der Rückführung
    def schlag(s,m,sek):
        k=(m,round(sek,1))
        if k not in s.k:
            f=hz(m);y=s.saite(f,sek,2.6 if s.art=='mandoline' else 1.1 if s.art=='gitarre' else .5)
            if s.art=='mandoline':y=y+s.saite(f*1.0035,sek,2.6);y=but(y[:,None],'highpass',220)[:,0]
            if s.art=='kontra':y=but(y[:,None],'lowpass',900)[:,0]
            w=glocke(y[:,None],{'mandoline':520,'gitarre':210,'kontra':90}[s.art],5,1.1)[:,0];s.k[k]=w/np.abs(w).max()
        return s.k[k]
    def ton(s,m,d,rel=.06,an=0):
        n=int((d+max(rel,.09))*SR);y=np.zeros(n)
        if s.art=='mandoline' and d>.32:
            t=0;i=0
            while t<d:h=s.schlag(m,.5);a=int((t+rng.normal(0,.003)*(i>0))*SR);a=max(0,a);u=h[:n-a];y[a:a+len(u)]+=u*(1 if i==0 else .55+.12*(i%2)+.12*np.sin(t/d*np.pi));t+=1/12.5;i+=1
        else:h=s.schlag(m,1.6)[:n];y[:len(h)]=h
        R=int(max(rel,.09)*SR);y[-R:]*=np.cos(np.linspace(0,np.pi/2,R))**2;return(y*min(.13/(np.sqrt((y[:SR//3]**2).mean())+1e-6),.9/(np.abs(y).max()+1e-6)))[:,None].astype('f4')
class Synth: # berechnet: Sägezähne aus Obertönen für die Italo-Disco
    laut=.5
    def __init__(s,art):s.art=art
    def ton(s,m,d,rel=.06,an=0):
        rel={'flaeche':.35,'saege':.14}.get(s.art,.05);n=int((d+rel)*SR);t=np.arange(n)/SR;y=np.zeros(n);f=hz(m);vib=.004*np.sin(2*np.pi*5.4*t)*np.clip(t*3-.4,0,1) if s.art=='saege' else 0
        for c in{'synthbass':(0,),'zupfsynth':(-5,5),'saege':(-9,0,9),'flaeche':(-12,-4,5,13)}[s.art]:
            p=rng.random()*6.28;ph=2*np.pi*f*2**(c/1200)*(t+(np.cumsum(vib)/SR if s.art=='saege' else 0))
            for k in range(1,int(min(30,7500/f))+1):
                hu={'synthbass':np.exp(-t*(2+k*1.6)),'zupfsynth':np.exp(-t*(5+k*1.1)),'saege':.35+.65*np.exp(-t*k*.8),'flaeche':1/(1+(f*k/1500)**2)}[s.art];y+=np.sin(k*(ph+p))/k*hu
        e=np.clip(t/{'flaeche':.18,'saege':.012}.get(s.art,.003),0,1)*np.clip((n/SR-t)/rel,0,1);y=y*e;return(y/(np.sqrt((y[:SR//3]**2).mean())+1e-6)*.11)[:,None].astype('f4')
V='VSCO-2-CE/';NR=r'_([A-G]#?\d)_'
I={}
def ins(n):
    if n in I:return I[n]
    if n in('akkordeon','mandoline','gitarre','kontra'):I[n]=Akkordeon() if n=='akkordeon' else Zupf(n);return I[n]
    if n in('synthbass','zupfsynth','saege','flaeche'):I[n]=Synth(n);return I[n]
    G='karoryfer.black-and-green-guitars/Samples/black/'
    D={'git':(G+'ord/*_f_*.wav',r'_([a-g]b?\d)_'),'gst':(G+'stac/*.wav',r'_([a-g]b?\d)_'),
     'bass':('karoryfer.black-and-blue-basses/Samples/darkblack/reg/*_f_*.wav',r'_([a-g]b?\d)_'),
     'zither':('hungarian_zither/Samples/mel/*.flac',r'_([a-g]b?\d)_'),
     'horn':(V+'Brass/F Horn/sus/*_v[34]_*.wav',NR),'pos':(V+'Brass/Tenor Trombone/sus/*_v[23]_*.wav',NR),'posst':(V+'Brass/Tenor Trombone/stac/*_v3_*.wav',NR),
     'trp':(V+'Brass/Trumpet/sus/*.wav',NR),'trpst':(V+'Brass/Trumpet/stac/*_v3_*.wav',NR),'tuba':(V+'Brass/Tuba/stac/*.wav',NR),
     'vspic':(V+'Strings/Violin Section/Spic/*.wav',NR),'vsus':(V+'Strings/Violin Section/susVib/*_v2.wav',NR),'vaspic':(V+'Strings/Viola Section/spic/*_v2_*.wav',NR),'vasus':(V+'Strings/Viola Section/susvib/*.wav',NR),
     'cspic':(V+'Strings/Cello Section/spic/*.wav',NR),'csus':(V+'Strings/Cello Section/susvib/*.wav',NR),'geige':(V+'Strings/Solo Violin/Arco Vib/*.wav',NR),
     'klar':(V+'Woodwinds/Clarinet/susLong/*.wav',NR),'klarst':(V+'Woodwinds/Clarinet/stac/*_v3_*.wav',NR)}
    I[n]=Instr(*D[n]);I[n].cent=.26 if n=='zither' else 0;return I[n]
VD=M+'virtuosity_drums/Samples/'
def trommel(n,v):
    pat={'kick':'kick/{0}_kick_snon_vl4_rr*','sn':'snare/{0}_snare_rimshot_vl*','snl':'snare/{0}_snare_center_vl%d.*'%max(12,min(31,int(12+v*18))),'hh':'hh/{0}_hh_closed_vl%d_rr*'%(4 if v>.7 else 3),'hho':'hh/{0}_hh_half_vl4_rr*','crash':'crash/{0}_crash_crash_vl3_rr*','bell':'ride/{0}_ride_bell_vl2_rr*','ride':'ride/{0}_ride_ride_vl3_rr*','lt':'ltom/{0}_ltom_center_vl1[3-5]*','ht':'htom/{0}_htom_center_vl1[3-5]*'}
    if n=='tb':fs=glob.glob(M+V+'Percussion/BDrumNewhit_v7*')
    elif n=='pk':return None
    elif n in('cowbell','tambourine','shaker'):fs=sorted(glob.glob(VD+'perc/close/'+n+'/*'));fs=fs[len(fs)//2:][:4]
    elif n=='amboss':fs=glob.glob(M+V+'Percussion/Anvil*')
    else:
        fs=sorted(glob.glob(VD+'mid/'+pat[n].format('mid')))
        if n=='sn':fs=fs[-3:]
    f=fs[rng.integers(len(fs))];x=norm(lade(f))
    if '/mid/' in f:
        g=f.replace('/mid/','/oh/').replace('mid_','oh_')
        if os.path.exists(g):y=norm(lade(g));L=min(len(x),len(y));x=x[:L]*.8+y[:L]*.45
    return x
norm=lambda x:x/(np.abs(x).max()+1e-9)
@lru_cache(300)
def _tk(n,v,k):return trommel(n,v)
def but(x,typ,f,o=2):return signal.sosfilt(signal.butter(o,f,typ,fs=SR,output='sos'),x,axis=0).astype('f4')
def glocke(x,f,db,q): # Glocken-EQ
    A=10**(db/40);w=2*np.pi*f/SR;al=np.sin(w)/2/q;b=np.array([1+al*A,-2*np.cos(w),1-al*A]);a=np.array([1+al/A,-2*np.cos(w),1-al/A]);return signal.lfilter(b/a[0],a/a[0],x,axis=0).astype('f4')
def amp(x,g,hell=1): # Röhrenverstärker mit Box
    x=but(x,'highpass',130);x=glocke(x,850,5,.7);y=signal.resample_poly(x*g,4,1,axis=0);y=np.tanh(y+.25*np.tanh(y*.5)**2)-0;y=np.tanh(y*1.8);y=signal.resample_poly(y,1,4,axis=0)[:len(x)]
    y=but(y,'highpass',85);y=but(y,'lowpass',4300+hell*900,4);y=glocke(y,2600,4,1);y=glocke(y,420,-3.5,.9);y=glocke(y,115,3,1);return y.astype('f4')
def halltext(sek,n=2):
    L=int(sek*SR);t=np.arange(L)/SR;x=rng.standard_normal((L,n)).astype('f4')*np.exp(-t*6.5/sek)[:,None];x[:int(.012*SR)]=0;return but(but(x,'lowpass',5200),'highpass',220)/np.sqrt(L)*5
hell=lambda x,db:(x+(10**(db/20)-1)*but(x,'highpass',5200,1)).astype('f4')
class Spur:
    def __init__(s,L):s.L=L;s.x=np.zeros((L+SR*6,2),'f4')
    def dazu(s,y,t,v=1,pan=0):
        i=int(t*SR)
        if i<0:i+=s.L
        if y.ndim==1:y=y[:,None]
        if y.shape[1]==1:y=np.repeat(y,2,1)
        y=y[:len(s.x)-i];s.x[i:i+len(y)]+=y*v*np.array([min(1,1-pan),min(1,1+pan)],'f4')
def runde(x,L): # Ausklang an den Anfang falten, damit die Schlaufe nahtlos ist
    y=x[:L].copy();r=x[L:];
    while len(r):n=min(L,len(r));y[:n]+=r[:n];r=r[n:]
    return y
def ringfx(f,x): # Effekt auf eine Schlaufe: einmal Vorlauf
    v=min(len(x),SR*3);return f(np.concatenate([x[-v:],x]))[v:v+len(x)]
def hall(x,sek,menge):
    h=halltext(sek);v=min(len(x),int(sek*SR));z=np.concatenate([x[-v:],x]);w=np.stack([signal.fftconvolve(z[:,c],h[:,c])[v:v+len(x)] for c in(0,1)],1);return (x+w*menge).astype('f4')
def noten(s): # 'E5.6 G5.2 -.4 | …'
    r=[];p=0
    for w in s.replace('|',' ').split():
        n,l=w.split('.');l=float(l)
        if n!='-':r.append((p,midi(n),l))
        p+=l
    return r,p
QU={'':(0,4,7),'m':(0,3,7),'7':(0,4,10),'5':(0,7,12)}
def akk(c):
    m=re.match(r'([A-G][#b]?)(.*)',c);r=midi(m[1]+'2');return r,QU[m[2]] # Grundton um 36 bis 47
STUECKE={}
VOR=dict(horn=.03,vspic=.045,vaspic=.04,cspic=.035,vsus=.07,vasus=.06,csus=.05,geige=.06,trp=.015,posst=.02,pos=.02,klar=.02,trpst=.01) # langsame Ansätze früher beginnen
def stueck(name,**k):STUECKE[name]=k
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'stuecke.py')).read())
def rendere(name,ziel):
    q=STUECKE[name];T=q['takt'];s16=60/q['bpm']/4;J=q.get('instr',{});AK=q['akk'].split();n=len(AK);tl=T*s16;L=int(round(n*tl*SR));hum=lambda a=.004:rng.normal(0,a)
    sp={k:Spur(L) for k in('basis','schlag','git','lead','hitze')};z=lambda b,s:b*tl+s*s16
    # Schlagzeug
    for b in range(n):
        teil=q['form'][b//8];mu=q['drums'][teil];letzt=b%8==7;dt=lambda s:z(b,s)+(q.get('swing',0)*s16 if s%4==2 else 0)
        for inst,pat in mu.items():
            zi='basis' if inst in('hh_','shaker','tambourine') else 'schlag';nm=inst.rstrip('_')
            p=pat[(b%2)*T:(b%2)*T+T] if len(pat)>T else pat
            if letzt and zi=='schlag' and inst in('sn','snl','kick','ht','lt'):p=p[:T//2]+'.'*(T-T//2)
            for s,c in enumerate(p):
                if c=='.':continue
                v={'x':.8,'X':1,'o':.42,'g':.22}[c];lv={'kick':1.15,'sn':.95,'snl':.8,'hh':.34,'hho':.36,'crash':.55,'bell':.38,'ride':.32,'lt':.9,'ht':.8,'tb':1.1,'cowbell':.3,'tambourine':.32,'shaker':.34,'amboss':.4}[nm]
                sp[zi].dazu(_tk(nm,v,int(rng.integers(4))),dt(s)+hum(.002),v*lv,{'hh':.25,'hho':.25,'ht':-.25,'lt':.3,'crash':-.35,'ride':.35,'bell':.35,'cowbell':.4,'tambourine':-.4,'shaker':-.3}.get(nm,0))
        if b%8==0 and not q.get('sanft'):sp['schlag'].dazu(_tk('crash',1,b//8%3),z(b,0),.55,-.3)
        if letzt and not q.get('sanft'):
            for s,(i,v) in enumerate(zip(['sn','ht','sn','ht','lt','sn','lt','lt'],[.6,.7,.7,.85,.8,.95,.9,1])):sp['schlag'].dazu(_tk(i,1,s%3),z(b,T-8+s),v*.85,0)
    # Bass
    for b,c in enumerate(AK):
        r,_=akk(c);r=r if r>=40-12 else r+12;r=r-12 if r>=40 else r;p=q['bass'][q['form'][b//8]];l=0
        for s in range(T):
            ch=p[s%len(p)]
            if ch=='.':continue
            d=1
            while s+d<T and p[(s+d)%len(p)]=='.':d+=1
            m=r+{'0':0,'8':12,'5':7,'3':akk(c)[1][1],'7':10,'2':-2,'4':-5}[ch]
            sp['basis'].dazu(ins(J.get('bass','bass')).ton(m,d*s16*.92,.04),z(b,s)+hum(.002),.95)
    # Rhythmusgitarren, zwei Spuren
    gi=[Spur(L),Spur(L)];clean=q.get('clean')
    for b,c in enumerate(AK):
        r,qu=akk(c);r=r if r>=40 else r+12;p=q['git'][q['form'][b//8]];p=p[(b%2)*T:(b%2)*T+T] if len(p)>T else p
        for s,ch in enumerate(p):
            if ch=='.':continue
            d=1
            while s+d<T and p[s+d]=='.':d+=1
            for k,G in enumerate(gi):
                iv=(0,7) if ch=='m' else (0,7,12) if not clean else (0,7,12,12+qu[1],19)
                if ch=='m':
                    for i in(0,) if not clean else(12,12+qu[1],19):G.dazu(ins(J.get('git','gst')).ton(r+i,s16*.9,.03),z(b,s)+hum(.003),.9)
                elif ch in 'cC':
                    for j,i in enumerate(iv):G.dazu(ins(J.get('git','git')).ton(r+i,min(d*s16*.96,3),.05),z(b,s)+j*(.006 if clean else .0015)+hum(.003),.62 if not clean else .5)
                else: # einzelner Riffton, Halbtöne über dem Grundton (0-9)
                    G.dazu(ins(J.get('git','git')).ton(r+int(ch),d*s16*.9,.03),z(b,s)+hum(.002),.95);G.dazu(ins(J.get('git','git')).ton(r+int(ch)+7,d*s16*.9,.03),z(b,s)+hum(.002),.5)
    for k,G in enumerate(gi):
        x=runde(G.x,L);x=ringfx(lambda y:amp(y,1.6 if clean else 16,clean and 1.6 or 1),x)
        x=x.mean(1,keepdims=True)*(q.get('gitlaut',.3));sp['git'].x[:L]+=np.repeat(x,2,1)*np.array([1,.12] if k==0 else [.12,1],'f4')
    # Melodien
    for zi in('lead','hitze','basis','schlag'):
        for st in q.get(zi,[]):
            tk0,name2,lv,okt,txt=st[:5];o=st[5] if len(st)>5 else {};nn,_=noten(txt)
            sub=Spur(L) if o.get('amp') else sp[zi]
            for w in range(o.get('mal',1)):
                for p0,m,l in nn:
                    t=z(tk0+w*o.get('nach',8),p0)+hum(.003)-VOR.get(name2,0);d=l*s16*o.get('leg',.95)
                    sub.dazu(ins(name2).ton(m+12*okt,d,o.get('rel',.09),o.get('an',0)),t,lv,o.get('pan',0))
            if o.get('amp'):x=ringfx(lambda y:amp(y,o['amp'],1.3),runde(sub.x,L));sp[zi].x[:L]+=x*lv*.42
    # Flächen und Läufe aus den Akkorden
    for zi,art,lv in q.get('auto',[]):
        for b,c in enumerate(AK):
            r,qu=akk(c);r0=r+12
            if art=='flaeche':
                for i,(nm,o) in zip(qu,(('csus',0),('vasus',12),('vsus',12))):sp[zi].dazu(ins(nm).ton(r0+i+o,tl*1.02,.25,.09),z(b,0)-.06,lv)
            if art=='spic': # Sechzehntel-Ostinato
                fig=[0,2,1,2] if T==16 else [0,1,2,1]
                for s in range(T):
                    i=qu[fig[s%4]%3]+(12 if s%8==6 else 0);v=lv*(1 if s%4==0 else .62)
                    sp[zi].dazu(ins('vaspic').ton(r0+12+i,s16*.9,.08),z(b,s)-.04+hum(.003),v,-.3);sp[zi].dazu(ins('cspic').ton(r0+qu[0]+(7 if s%4==2 else 0),s16*.9,.08),z(b,s)-.035+hum(.003),v*.9,.3)
            if art=='stoss': # Blechbläser auf den Akzenten
                for s in q['stoss']:
                    for nm,i,pa in(('posst',0,.2),('posst',7,.3),('trpst',12+qu[1],-.3),('trpst',19,-.2)):sp[zi].dazu(ins(nm).ton(r0+i,s16*1.6,.09),z(b,s)-VOR[nm]+hum(.004),lv,pa)
            if art=='pauke':
                for s in(0,T//2+2,T-2) if b%2 else(0,T//2):sp[zi].dazu(_tk('tb',1,s%4),z(b,s),lv)
            if art=='hack': # Hackbrett-Läufe
                for s in range(0,T,2):sp[zi].dazu(ins('zither').ton(r0+24+[qu[0],qu[2],qu[1],qu[2],12,qu[2]][s//2%6],s16*3,.2),z(b,s)+hum(.003),lv,.35)
            if art=='quetsch': # Akkordeon hält den Akkord, mit einem Balgdruck pro Schunkelschlag
                for s in(0,6):
                    for i in qu:sp[zi].dazu(ins('akkordeon').ton(r0+12+i,s16*5.4,.08,.05),z(b,s),lv*(1 if s==0 else .75),-.25)
            if art=='synthflaeche':
                for i in qu:sp[zi].dazu(ins('flaeche').ton(r0+12+i,tl*.98),z(b,0),lv)
            if art=='triolen': # Tarantella-Läufe in Achteln
                for j,i in enumerate([12,qu[2],qu[1],qu[2],12,12+qu[1]]):sp[zi].dazu(ins('mandoline').ton(r0+24+i,s16*1.8,.08),z(b,j*2)+hum(.003),lv*(1 if j%3==0 else .7),.35)
            if art=='nach': # Nachschlag im Ländler
                for s in range(4,T,4):
                    for i in qu:sp[zi].dazu(ins('zither').ton(r0+12+i,s16*2,.1),z(b,s)+hum(.003),lv,-.3)
    out={}
    for k,S in sp.items():
        x=runde(S.x,L)
        if k=='basis':x=ringfx(lambda y:but(y,'highpass',35),x);x=hall(x,.7,.05)
        if k=='schlag':x=hall(x,.9,.13);x=np.tanh(x*1.5)/1.35
        if k=='git':x=hall(x,q.get('githall',.6),.10)
        if k=='lead':x=hall(x,q.get('leadhall',2.0),.32)
        if k=='hitze':x=hall(x,1.8,.25)
        out[k]=hell(x,{'schlag':7,'basis':5}.get(k,4))
    ZIEL={'basis':.12,'schlag':.115,'git':.085,'lead':.088,'hitze':.085};
    for k in out:out[k]*=ZIEL[k]*q.get('pegel',{}).get(k,1)/(np.sqrt((out[k]**2).mean())+1e-9)
    assert all(abs(noten(m[4])[1]%T)<1e-6 for m in q['lead']+q.get('hitze',[])),name
    ges=sum(out.values());sp_=np.percentile(np.abs(ges),99.95);f=.8/sp_
    for k in out:out[k]=np.clip(np.tanh(out[k]*f*1.0),-.97,.97)
    v=int(.12*SR);os.makedirs(ziel,exist_ok=True)
    for k,x in out.items():
        y=np.concatenate([x[-v:],x,x[:v]]);p=f'{ziel}/{name}-{k}';sf.write(p+'.wav',y,SR,subtype='PCM_16')
        subprocess.run(['ffmpeg','-v','error','-y','-i',p+'.wav','-c:a','libmp3lame','-b:a','80k' if k!='lead' else '72k','-joint_stereo','1',p+'.mp3'],check=True);os.remove(p+'.wav')
    print(name,'Schlaufe',L/SR,'Pegel',{k:round(float(np.sqrt((x**2).mean())),3) for k,x in out.items()},'kB',sum(os.path.getsize(f'{ziel}/{name}-{k}.mp3') for k in out)//1024,flush=True)
def finale(ziel): # Alphorn-Finale für den Sieg
    b=60/104;S=Spur(int(13*SR));al=lambda t,m,d,v=1,pa=0,n='horn':S.dazu(ins(n).ton(m,d,.35,.02),t*b+.05,v,pa)
    # Naturtonreihe auf G, eine Stimme ruft, dann drei Stimmen
    for t,m,d in((0,55,.7),(.75,59,.7),(1.5,62,.45),(2,67,1.8),(4,64,.7),(4.75,62,.7),(5.5,59,.45),(6,62,1.9)):al(t,m,d*b,1.5)
    for t,ac,d in((8,(55,62,67),.7),(8.75,(59,62,71),.7),(9.5,(62,67,71),.45),(10,(60,64,72),1.8),(12,(62,66,69),.9),(13,(62,66,72),.9),(14,(55,62,67,71),5)):
        for j,m in enumerate(ac):al(t,m,d*b,[1.1,1,1.3,1][j],[-.3,.3,0,.1][j]);
        al(t,ac[0]-12,d*b,.8,0,'pos')
    for t in(8,10,12,13,14):S.dazu(_tk('tb',1,int(t)%4),t*b+.05,1)
    for k in range(8):S.dazu(_tk('snl',.5+k*.05,k),(13+k/8)*b+.05,.25+k*.06)
    S.dazu(_tk('crash',1,1),14*b+.05,.7,-.2);S.dazu(_tk('crash',1,2),8*b+.05,.45,.3)
    for k,m in enumerate((67,71,74,79,83,86)):S.dazu(ins('zither').ton(m,2.5,.4),(14+k*.12)*b+.05,.7,.3)
    x=S.x[:int(12.8*SR)];h=halltext(3.2);x=x+.5*np.stack([signal.fftconvolve(x[:,c],h[:,c])[:len(x)] for c in(0,1)],1);x[-SR:]*=np.linspace(1,0,SR)[:,None]**2
    x=hell(x,3);x=np.tanh(x/np.percentile(np.abs(x),99.9)*.9);sf.write(ziel+'/finale.wav',x*.95,SR);subprocess.run(['ffmpeg','-v','error','-y','-i',ziel+'/finale.wav','-c:a','libmp3lame','-b:a','96k',ziel+'/finale.mp3'],check=True);os.remove(ziel+'/finale.wav')
def radio(ziel,namen): # alle fünf Spuren fest gemischt in einer Datei, für das Autoradio. Die Spuren müssen schon in ziel liegen
    for n in namen:
        x=0
        for k,v in(('basis',1),('schlag',.95),('git',.85),('lead',1.05),('hitze',.45)):
            r=subprocess.run(['ffmpeg','-v','error','-i',f'{ziel}/{n}-{k}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True);x=x+np.frombuffer(r.stdout,'f4').reshape(-1,2)*v
        x=x/np.sqrt((x**2).mean())*.17;x=np.tanh(x*1.1)/1.1;sf.write(f'{ziel}/r.wav',x,SR);subprocess.run(['ffmpeg','-v','error','-y','-i',f'{ziel}/r.wav','-c:a','libmp3lame','-b:a','96k',f'{ziel}/radio-{n}.mp3'],check=True);os.remove(f'{ziel}/r.wav');print('radio',n,len(x)/SR,os.path.getsize(f'{ziel}/radio-{n}.mp3')//1024,'kB',flush=True)
if __name__=='__main__':
    if 'radio' in sys.argv:radio(sys.argv[1],sys.argv[3:]);sys.exit()
    if 'finale' in sys.argv:finale(sys.argv[1]);sys.exit()
    for n in sys.argv[2:]:rendere(n,sys.argv[1])
