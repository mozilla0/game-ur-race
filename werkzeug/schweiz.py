"""Bereitet die Landschaft für den Open-World-Modus auf: echtes Gelände und echte Strassen, verkleinert.

Aufruf: python3 werkzeug/schweiz.py [Arbeitsordner]    (braucht numpy, scipy, pillow, shapely, pyarrow, requests)
Ergebnis: welt/strassen.json (Strassen, Knoten, Orte, Seen) und welt/gelaende.bin (Höhen und Bodenart im Raster)

Quellen: Overture Maps (Strassen, Seen, Wald, Siedlungen; aus OpenStreetMap, Lizenz ODbL) und
AWS Terrain Tiles (Höhen, unter anderem Copernicus EU-DEM). Beide liegen offen auf Amazon S3.

Massstab: waagrecht 1:6, Höhen 1:5. Kehren sind im Massstab 1:6 zu eng für ein Kart. Darum schiebt loese()
Strassen auseinander, die sich zu nahe kommen, bis überall Platz ist und keine Kurve enger als etwa 12 m wird.
"""
import sys,os,io,re,json,math,heapq,collections,pickle
from concurrent.futures import ThreadPoolExecutor
import numpy as np,requests,shapely,shapely.ops
import pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates,distance_transform_edt
from scipy.spatial import cKDTree
ORDNER=sys.argv[1] if len(sys.argv)>1 else '/tmp/schweiz';os.makedirs(ORDNER,exist_ok=True)
ZIEL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','welt');os.makedirs(ZIEL,exist_ok=True)
BB=(8.30,46.48,9.15,47.27)
LON0,LAT0=8.75,46.88
FLACH,HOCH,BASIS=6.,5.,400.                  # Massstab waagrecht, Massstab der Höhen, Höhe 0 in m ü. M.
KX=111320*math.cos(math.radians(LAT0))/FLACH;KY=111200/FLACH
XY=lambda lon,lat:np.stack([(np.asarray(lon)-LON0)*KX,(np.asarray(lat)-LAT0)*KY],-1)

# ---------- Herunterladen ----------
OV='https://overturemaps-us-west-2.s3.amazonaws.com/';STAND=os.environ.get('OVERTURE','release/2026-12-16.0/')
netz=requests.Session();netz.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=32,max_retries=4))
class Fern(io.RawIOBase): # Datei auf S3, von der nur die nötigen Stücke geladen werden
    def __init__(s,k,n):s.k=k;s.n=n;s.p=0
    def readable(s):return True
    def seekable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):s.p=[o,s.p+o,s.n+o][w];return s.p
    def read(s,n=-1):
        if n<0:n=s.n-s.p
        if not n:return b''
        r=netz.get(OV+s.k,headers={'Range':f'bytes={s.p}-{s.p+n-1}'});r.raise_for_status();s.p+=len(r.content);return r.content
def hole(pfad,spalten):
    ziel=os.path.join(ORDNER,re.search('type=(\\w+)',pfad)[1]+'.parquet')
    if not os.path.exists(ziel):
        r=netz.get(OV,params={'list-type':2,'prefix':STAND+pfad}).text;ds=[(k,int(n)) for k,n in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',r)]
        def gruppen(d):
            f=pq.ParquetFile(Fern(*d));l=[]
            for g in range(f.metadata.num_row_groups):
                rg=f.metadata.row_group(g);v={c.path_in_schema[5:]:c.statistics for c in map(rg.column,range(rg.num_columns)) if c.path_in_schema.startswith('bbox.')}
                if v['xmin'].min<BB[2] and v['xmax'].max>BB[0] and v['ymin'].min<BB[3] and v['ymax'].max>BB[1]:l.append((d,g))
            return l
        def lies(a):
            t=pq.ParquetFile(Fern(*a[0]),pre_buffer=False).read_row_group(a[1],columns=spalten+['bbox','geometry']);b=t['bbox'].combine_chunks();f=b.field
            return t.filter(pc.and_(pc.and_(pc.less(f('xmin'),BB[2]),pc.greater(f('xmax'),BB[0])),pc.and_(pc.less(f('ymin'),BB[3]),pc.greater(f('ymax'),BB[1]))))
        with ThreadPoolExecutor(12) as ex:pq.write_table(pa.concat_tables(ex.map(lies,sum(ex.map(gruppen,ds),[]))),ziel)
    return pq.read_table(ziel).to_pylist()
def hoehenbild(z=11): # Kacheln zusammensetzen, liefert Höhe an Längen- und Breitengraden
    n=2**z;kx=lambda lon:(lon+180)/360*n;ky=lambda lat:(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n
    x0,x1,y0,y1=int(kx(BB[0]))-1,int(kx(BB[2]))+1,int(ky(BB[3]))-1,int(ky(BB[1]))+1;A=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    def lade(k):
        x,y=k;p=os.path.join(ORDNER,f'h{z}-{x}-{y}.png')
        if not os.path.exists(p):
            r=netz.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png');r.raise_for_status();open(p,'wb').write(r.content)
        a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32);A[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    with ThreadPoolExecutor(12) as ex:list(ex.map(lade,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]))
    return lambda lon,lat:map_coordinates(A,[(ky(lat)-y0)*256-.5,(kx(lon)-x0)*256-.5],order=1,mode='nearest')

# ---------- Netz: Orte, Knoten, Kanten ----------
ORTE=dict(schaenis=('Schänis',9.045,47.160),rufi=('Rufi',9.0390,47.1710),maseltrangen=('Maseltrangen',9.0330,47.1830),benken=('Benken',9.0050,47.2000),tuggen=('Tuggen',8.9560,47.2050),siebnen=('Siebnen',8.9069,47.1911),
 lachen=('Lachen',8.8540,47.1870),pfaeffikon=('Pfäffikon',8.7780,47.1990),rapperswil=('Rapperswil',8.8190,47.2270),schmerikon=('Schmerikon',8.9440,47.2280),eschenbach=('Eschenbach',8.9200,47.2360),
 reichenburg=('Reichenburg',8.9720,47.1790),niederurnen=('Niederurnen',9.0355,47.1490),naefels=('Näfels',9.0640,47.0990),glarus=('Glarus',9.0670,47.0400),schwanden=('Schwanden',9.0720,46.9940),linthal=('Linthal',8.9980,46.9200),
 urnerboden=('Urnerboden',8.9000,46.8900),klausen=('Klausenpass 1948 m',8.8550,46.8680),unterschaechen=('Unterschächen',8.7700,46.8640),buerglen=('Bürglen',8.6633,46.8751),spiringen=('Spiringen',8.7276,46.8727),altdorf=('Altdorf',8.6420,46.8815),flueelen=('Flüelen',8.6245,46.9020),
 sisikon=('Sisikon',8.6220,46.9490),brunnen=('Brunnen',8.6060,46.9950),schwyz=('Schwyz',8.6530,47.0210),seewen=('Seewen',8.6280,47.0270),goldau=('Goldau',8.5460,47.0480),steinen=('Steinen',8.6120,47.0490),sattel=('Sattel',8.6360,47.0810),
 rothenthurm=('Rothenthurm',8.6760,47.1050),biberbrugg=('Biberbrugg',8.7230,47.1540),schindellegi=('Schindellegi',8.7130,47.1740),einsiedeln=('Einsiedeln',8.7490,47.1290),willerzell=('Willerzell',8.7930,47.1290),
 sattelegg=('Sattelegg 1190 m',8.8470,47.1250),unteriberg=('Unteriberg',8.8060,47.0620),oberiberg=('Oberiberg',8.7810,47.0390),ibergeregg=('Ibergeregg 1406 m',8.7330,47.0180),muotathal=('Muotathal',8.7640,46.9760),
 pragel=('Pragelpass 1550 m',8.8690,47.0000),kloental=('Klöntal',8.9800,47.0270),seedorf=('Seedorf',8.6120,46.8820),attinghausen=('Attinghausen',8.6290,46.8625),schattdorf=('Schattdorf',8.6540,46.8640),
 erstfeld=('Erstfeld',8.6503,46.8205),silenen=('Silenen',8.6695,46.7921),amsteg=('Amsteg',8.6703,46.7711),bristen=('Bristen',8.6918,46.7694),intschi=('Intschi',8.6487,46.7602),gurtnellen=('Gurtnellen',8.6225,46.7285),wassen=('Wassen',8.5990,46.7070),goeschenen=('Göschenen',8.5890,46.6680),
 schoellenen=('Schöllenen',8.5880,46.6500),andermatt=('Andermatt',8.5930,46.6360),hospental=('Hospental',8.5690,46.6190),gotthard=('Gotthardpass 2106 m',8.5650,46.5560),tremola=('Tremola',8.5780,46.5400),airolo=('Airolo',8.6110,46.5290),
 oberalp=('Oberalppass 2044 m',8.6710,46.6590),tschamut=('Tschamut',8.7000,46.6570),sedrun=('Sedrun',8.7720,46.6800),realp=('Realp',8.5030,46.5980),furka=('Furkapass 2429 m',8.4150,46.5725),gletsch=('Gletsch',8.3610,46.5620))
ORTE.update(flueelen_a=('Flüelen',8.6262,46.8948),erstfeld_a=('Erstfeld A2',8.6365,46.8347),erstfeld_n=('Erstfeld',8.6452,46.8355)) # Knoten ohne eigene Ortstafel
ORTE.update(delta=('',8.6178,46.8876),reuss=('',8.6222,46.8752),postmatt=('',8.6283,46.8655),ripshausen=('',8.6310,46.8540),bocki=('',8.6340,46.8440));OFFEN={('amsteg','goeschenen','a')} # hier liegen Autobahn und Landstrasse zu nah übereinander für Tunnel, im Spiel führt die Autobahn offen daneben
TERRASSE=dict(goeschenen=(110,62),wassen=(115,62),gurtnellen=(95,58),intschi=(70,55),amsteg=(120,62),bristen=(105,62),spiringen=(90,58)) # Radius um den Ort und Tiefe neben der Strasse
OHNE={'delta','reuss','postmatt','ripshausen','bocki','flueelen_a','erstfeld_a','erstfeld_n'}
# was auf den Wegweisern steht, wenn es nicht der Name des Knotens am anderen Ende ist: (Richtung Anfang, Richtung Ende)
SCHILD={('flueelen_a','erstfeld_a','a'):('Flüelen','Gotthard'),('erstfeld_a','amsteg','a'):('Flüelen A2','Gotthard'),('amsteg','goeschenen','a'):('Flüelen A2','Gotthard'),('flueelen_a','erstfeld_a','p'):('Seedorf','Seedorf'),('amsteg','goeschenen','h'):('Amsteg','Wassen'),('erstfeld_a','erstfeld_n','h'):('Autobahn A2','Erstfeld')}
# Art: a Autobahn, h Hauptstrasse, p Passstrasse. Erster und letzter Name sind Knoten, dazwischen liegen Wegpunkte.
KANTEN=[s.split() for s in '''h niederurnen schaenis rufi maseltrangen benken tuggen
h niederurnen naefels glarus
p glarus schwanden linthal urnerboden klausen unterschaechen spiringen buerglen altdorf
p glarus kloental pragel muotathal schwyz
h tuggen siebnen
p siebnen sattelegg willerzell einsiedeln
h pfaeffikon rapperswil
h pfaeffikon schindellegi biberbrugg
h biberbrugg einsiedeln
h biberbrugg rothenthurm sattel
h sattel schwyz
h goldau steinen sattel
p einsiedeln unteriberg oberiberg ibergeregg schwyz
h schwyz brunnen
h brunnen sisikon flueelen flueelen_a
h flueelen_a altdorf
h altdorf schattdorf erstfeld_n
h erstfeld_n erstfeld silenen amsteg
h amsteg intschi gurtnellen wassen goeschenen
p amsteg bristen
p flueelen_a delta seedorf reuss postmatt attinghausen ripshausen bocki erstfeld_a
h erstfeld_a erstfeld_n
p goeschenen schoellenen andermatt
h andermatt hospental
p hospental gotthard tremola airolo
p andermatt oberalp tschamut sedrun
p hospental realp furka gletsch
a niederurnen reichenburg
a reichenburg siebnen
a siebnen lachen pfaeffikon
a reichenburg tuggen
a tuggen schmerikon eschenbach rapperswil
a goldau seewen
h seewen schwyz
a flueelen_a erstfeld_a
a erstfeld_a amsteg
a amsteg goeschenen
a goeschenen airolo'''.split('\n')]
KL=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','service','living_street','pedestrian','track'] # ab residential nur für Dorfstrassen (Art d) und Nebenwege (Art w)
PREIS={'a':[1,1.6,4,6,8,20,99,99,99,99,99],'h':[6,1.3,1,1.05,1.3,2.2,99,99,2.2,2.2,99],'p':[6,1.3,1,1.05,1.2,1.5,99,99,2.2,2.2,99],'d':[9,3,1,1,1,1,1,1.3,99,99,99],'w':[99,9,6,3,1,1,1.2,1.5,1.2,2,1.8]}

NEBENWEG={('flueelen_a','erstfeld_a','p')} # links der Reuss, setzt sich in echt aus Nebenwegen zusammen
LUECKE={('flueelen_a','delta'),('ripshausen','bocki')} # hier gibt es in echt keine durchgehende Strasse
FEST={'siebnen':XY(8.9069,47.1911)} # hier kreuzt die Autobahn eine Strasse, ohne dass das Netz dort einen Punkt hätte
def strassennetz(): # kürzeste Wege im echten Netz
    nach=collections.defaultdict(list);ort={};n=0
    for s in hole('theme=transportation/type=segment/',['id','subtype','class','subclass','names','road_flags','connectors']):
        if s['subtype']!='road' or s['class'] not in KL or not s['geometry'] or s['subclass'] in('driveway','parking_aisle'):continue
        c=np.array(shapely.from_wkb(s['geometry']).coords)[:,:2];p=XY(c[:,0],c[:,1]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        if d[-1]<=0:continue
        k=KL.index(s['class']);an=lambda w:np.array([np.interp(w,d,p[:,0]),np.interp(w,d,p[:,1])]);q=sorted((c['at'],c['connector_id']) for c in s['connectors'])
        tu=[tuple(f['between'] or(0,1)) for f in s['road_flags'] or [] if 'is_tunnel' in f['values']]
        for(a,i),(b,j) in zip(q,q[1:]):
            if i==j:continue
            A,B=a*d[-1],b*d[-1];m=(d>A)&(d<B);w=np.vstack([an(A),p[m],an(B)]);t=any(u<=(a+b)/2<=v for u,v in tu);ort[i],ort[j]=w[0],w[-1]
            nach[i].append((j,B-A,k,w,t));nach[j].append((i,B-A,k,w[::-1],t))
    ids=list(ort);P=np.array([ort[i] for i in ids]);hat={a:np.array([any((e[2]==0)==(a=='a') and(e[2]<5 or a=='d' and e[2]<8 or a=='w') for e in nach[i]) for i in ids]) for a in 'ahpdw'}
    def such(name,art):return ids[int(np.where(hat[art],np.hypot(*(P-XY(*ORTE[name][1:])).T),1e9).argmin())]
    def weg(a,b,art):
        D={a:0};V={};h=[(0,0,a)];z=0
        while h:
            d,_,u=heapq.heappop(h)
            if u==b:break
            if d>D[u]:continue
            for e in nach[u]:
                w=d+e[1]*PREIS[art][e[2]]
                if w<D.get(e[0],1e18):D[e[0]]=w;V[e[0]]=(u,e);z+=1;heapq.heappush(h,(w,z,e[0]))
        r=[]
        while b!=a:u,e=V[b];r.append(e);b=u
        return r[::-1]
    out=[]
    for art,*namen in KANTEN:
        pu,tu=[],[];wa='w' if(namen[0],namen[-1],art) in NEBENWEG else art;fa,fe=art=='a' and namen[0] in FEST,art=='a' and namen[-1] in FEST
        if fa:namen=['reichenburg']+namen[1:]
        if fe:namen[-1]='lachen'
        for a,b in zip(namen,namen[1:]):
            if(a,b) in LUECKE:pu+=[ort[such(a,wa)],ort[such(b,wa)]];tu+=[0,0];continue
            for e in weg(such(a,wa),such(b,wa),wa):pu+=list(e[3]);tu+=[e[4]]*len(e[3])
        pu,tu=np.array(pu),np.array(tu,float)
        if fa or fe:i=int(np.hypot(*(pu-FEST['siebnen']).T).argmin());pu,tu=(pu[i:],tu[i:]) if fa else (pu[:i+1],tu[:i+1])
        out.append((pu,tu))
    return out

def gleichmaessig(p,schritt,*mit):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))];g=np.r_[True,np.diff(d)>1e-6];d=d[g];n=max(4,round(d[-1]/schritt));s=np.linspace(0,d[-1],n+1);f=lambda v:np.interp(s,d,v[g])
    return(np.stack([f(p[:,i]) for i in range(p.shape[1])],1),*[f(m) for m in mit])
def ohne_schlaufen(p,t,weit=14,laenge=260): # Umwege an Anschlüssen: kommt die Linie an sich selbst vorbei, fällt die Schlaufe weg
    i,k=0,[]
    while i<len(p):
        k.append(i);d=np.hypot(*(p[i+2:]-p[i]).T);j=[q for q in np.nonzero(d<weit*.35)[0] if q*8<laenge];i=i+2+max(j) if j else i+1
    return p[k],t[k]
SCHRITT=8.
def kehren(p,t):
    """Findet Kehren im echten Verlauf und zeichnet sie so gross nach, dass ein Kart durchkommt."""
    p,t=gleichmaessig(p,4,t);n=len(p);h=14;f=np.zeros(n,bool);g=np.zeros(n)
    for i in range(h,n-h):f[i]=np.hypot(*(p[i+h]-p[i-h]))<h*8*.5
    z=[];i=0
    while i<n:
        if f[i]:
            j=i
            while j<n and f[j:j+45].any():j+=1
            z.append([max(0,i-6),min(n-1,j+5)]);i=j
        i+=1
    aus=[];wo=0;ga=[];T_=[]
    for a,b in z:
        if a<=wo+9 or b>=n-10:continue
        w=np.unwrap(np.arctan2(*np.diff(gaussian_filter1d(p[a:b+1],1.5,axis=0),axis=0).T[::-1]));k=0;letzt=w[0]
        for v in w: # Richtungswechsel von mehr als 110 Grad zählen
            if abs(v-letzt)>math.radians(110):k+=1;letzt=v+(math.radians(70) if v>letzt else -math.radians(70))
        k=min(k,12);print('Zone',a,b,'Kehren',k) if os.environ.get('LAUT') else 0
        if k<2:continue
        k+=k%2;lang=(b-a)*4;A0,B0=a,b # Platz schaffen: die Zone wächst, bis die Kehren hineinpassen
        while np.hypot(*(p[b]-p[a]))<k*29+30 and (a>wo+9 or b<n-10) and A0-a<36:a=max(wo+9,a-2);b=min(n-10,b+2)
        c=p[b]-p[a];l=np.hypot(*c);u=c/l;v=np.array([-u[1],u[0]]);bein=np.clip(lang/k-20,45,95);k=int(min(k,(l-20)//29));k-=k%2
        if k<2:continue
        mitte=p[A0:B0+1].mean(0);q=np.clip((mitte-p[a])@v,-30,30);R=l/(k+1)/2;R=min(R,15);s0=(l-2*R*k)/2;ln=[p[a]+u*2]
        for j in range(k+1): # Gerade j quer zur Achse, dann ein Halbkreis
            y=s0+2*R*j;r=1 if j%2==0 else -1;e=[q-r*bein/2,q+r*bein/2]
            if j==0:e[0]=0
            if j==k:e[1]=0
            m=max(2,int(abs(e[1]-e[0])/6));ln+=[p[a]+u*y+v*x for x in np.linspace(e[0],e[1],m)]
            if j<k:ln+=[p[a]+u*(y+R-R*math.cos(w))+v*(e[1]+r*R*math.sin(w)) for w in np.linspace(0,math.pi,7)[1:-1]]
        ln.append(p[b]-u*2);aus+=list(p[wo:a]);ga+=[0]*(a-wo);T_+=list(t[wo:a]);aus+=ln;ga+=[0]*2+[1]*(len(ln)-4)+[0]*2;T_+=[0]*len(ln);wo=b+1
    aus+=list(p[wo:]);ga+=[0]*(n-wo);T_+=list(t[wo:]);return np.array(aus),np.array(T_,float),np.array(ga,float)
ABSTAND={'schwyz':215,'sattel':130,'einsiedeln':170,'glarus':170} # so weit um den Knoten beginnen die Strassen neu, weil sie in echt gemeinsam in den Ort führen
WEIT={'amsteg':180} # Autobahn und Kantonsstrasse kreuzen sich bis Göschenen mehrmals, im Spiel gibt es keine Unterführungen
def entwirre(L,knoten,weit=70):
    """Laufen zwei Strassen vom gleichen Knoten aus nebeneinander und kreuzen sich, tauschen sie bis zur Kreuzung den Weg."""
    for k in knoten:
        e=[(i,s) for i,q in enumerate(L) for s in(0,1) if q[1+s]==k]
        for x in range(len(e)):
            for y in range(x):
                (i,s),(j,u)=e[x],e[y];A,B=(L[i][3][::1-2*s],L[j][3][::1-2*u]);fern=WEIT.get(k,weit);m=min(130,len(A),len(B));d,w=cKDTree(B[:m]).query(A[:m]);eng=np.nonzero(d<10)[0];a=int(eng[-1]) if len(eng) else 0;b=int(w[a])
                if a>20 and (d[:a]<14).mean()>.9 and a+12<len(A) and b+12<len(B): # gemeinsames Stück: nebeneinander legen, jede auf der Seite, auf der sie nachher weitergeht
                    r=np.gradient(A[:a+1],axis=0);r=gaussian_filter1d(r,3,axis=0,mode='nearest');r/=np.hypot(*r.T)[:,None]+1e-9;q=np.c_[-r[:,1],r[:,0]];v=A[a+12]-B[b+12];g=1 if v@q[-1]>0 else -1;M=A[:a+1].copy();print('nebeneinander',L[i][1:3],L[j][1:3],a,b)
                    A[1:a+1]=(M+q*g*13)[1:];n=np.linspace(0,a,b+1);B[1:b+1]=np.c_[[np.interp(n,np.arange(a+1),(M-q*g*13)[:,c]) for c in(0,1)]].T[1:];continue
                for _ in range(8):
                    (i,s),(j,u)=e[x],e[y];A,B=(L[i][3][::1-2*s],L[j][3][::1-2*u]);best=None
                    for a in range(2,min(fern,len(A)-8)):
                        r=A[a+1]-A[a];o=B[2:fern+1]-A[a];w=B[3:fern+2]-B[2:fern+1][:len(B[3:fern+2])];o=o[:len(w)];det=r[0]*w[:,1]-r[1]*w[:,0]
                        with np.errstate(all='ignore'):f=(o[:,0]*w[:,1]-o[:,1]*w[:,0])/det;g=(o[:,0]*r[1]-o[:,1]*r[0])/det
                        m=np.nonzero((f>=0)&(f<1)&(g>=0)&(g<1))[0]
                        if len(m):best=(a,2+int(m[-1]))
                    if not best:break
                    a,b=best;print('entwirrt',L[i][1:3],L[j][1:3],a,b);neu=[]
                    for q,s_,Z,W,c,d in((L[i],s,A,B,a,b),(L[j],u,B,A,b,a)):
                        t,g=q[4][::1-2*s_],q[5][::1-2*s_];n=np.linspace(0,c,d+1);neu.append((q,s_,np.vstack([W[:d+1],Z[c+1:]]),np.r_[np.interp(n,np.arange(c+1),t[:c+1]),t[c+1:]],np.r_[np.zeros(d+1),g[c+1:]]))
                    for q,s_,P_,t,g in neu:q[3],q[4],q[5]=P_[::1-2*s_].copy(),t[::1-2*s_].copy(),g[::1-2*s_].copy()
def loese(K,knoten,runden=700):
    """Glättet alle Strassen und schiebt sie auseinander, wo sie sich näher als nötig kommen."""
    L=[]
    for art,a,b,p,t in K:
        if(a,b,art) in OFFEN:t=t*0
        p,t,g=kehren(p,t) if art=='p' and(a,b,art) not in NEBENWEG else (*ohne_schlaufen(*gleichmaessig(p,SCHRITT,t)),None);g=np.zeros(len(p)) if g is None else g;A,B=knoten[a],knoten[b]
        for ende,z,r in((0,A,ABSTAND.get(a,100)),(1,B,ABSTAND.get(b,100))): # Anfang und Ende beim Knoten abschneiden, dort beginnt ein gerades Stück
            d=np.hypot(*(p-z).T);n=len(p)
            if ende==0:i=max(np.nonzero(d[:n//3]<r)[0],default=0);p,t,g=p[i:],t[i:],g[i:]
            else:i=min(np.nonzero(d[-(n//3):]<r)[0],default=n//3-1)+n-n//3;p,t,g=p[:i+1],t[:i+1],g[:i+1]
        p=np.vstack([A,p,B]);t=np.r_[t[0],t,t[-1]];g=np.r_[0,g,0];p,t,g=gleichmaessig(p,SCHRITT,t,g);p=np.where(g[:,None]>.3,p,gaussian_filter1d(p,2.2,axis=0,mode='nearest'));p[0],p[-1]=A,B;L.append([art,a,b,p,t,g])
    entwirre(L,knoten)
    # an jedem Knoten mindestens 62 Grad zwischen den Strassen
    for k,z in knoten.items():
        e=[(i,s) for i,q in enumerate(L) for s in(0,1) if q[1+s]==k];w=[]
        for i,s in e:p=L[i][3];v=p[14 if s==0 else -15]-z if len(p)>32 else p[len(p)//2]-z;w.append(math.atan2(v[1],v[0]))
        w=np.array(w);mind=math.radians(62 if len(e)<6 else 56)
        for _ in range(400):
            for i in range(len(w)):
                for j in range(i):
                    d=(w[i]-w[j]+math.pi)%(2*math.pi)-math.pi
                    if abs(d)<mind:s=(mind-abs(d))/2*(1 if d>=0 else -1)*.5;w[i]+=s;w[j]-=s
        for(i,s),a in zip(e,w):
            p=L[i][3];r=np.array([math.cos(a),math.sin(a)]);stu=z+r*np.arange(6)[:,None]*SCHRITT;L[i][3]=np.vstack([stu,p[6:]]) if s==0 else np.vstack([p[:-6],stu[::-1]])
    fest=6 # in der Formel unten bi höchstens mit .2 gewichten: darüber schaukelt sich jeder zweite Punkt auf, und gerade Strassen werden wellig
    for rd in range(runden):
        if rd%25==0:
            for q in L:
                m=gleichmaessig(q[3][fest-1:-fest+1],SCHRITT,q[4][fest-1:-fest+1],q[5][fest-1:-fest+1]);q[3]=np.vstack([q[3][:fest-1],m[0],q[3][-fest+1:]]);q[4],q[5]=[np.r_[q[w][:fest-1],m[w-3],q[w][-fest+1:]] for w in(4,5)]
            nr=np.concatenate([np.full(len(q[3]),i) for i,q in enumerate(L)]);lf=np.concatenate([np.arange(len(q[3])) for q in L]);nn=np.concatenate([np.arange(len(q[3]))[::-1] for q in L])
            br=np.concatenate([np.full(len(q[3]),{'a':25.,'h':14.,'p':13.,'d':11.}[q[0]]) for q in L]);tief=np.concatenate([gaussian_filter1d(q[4],3) for q in L])>.6;frei=(lf>=fest)&(nn>=fest);P=np.concatenate([q[3] for q in L]);U=P.copy();G=np.concatenate([q[5] for q in L])[:,None]
            anf=np.array([ [knoten_nr[q[1]],knoten_nr[q[2]]] for q in L]) if (knoten_nr:={k:i for i,k in enumerate(knoten)}) else None
        b=cKDTree(P).query_pairs(52,output_type='ndarray');i,j=b.T;v=P[i]-P[j];d=np.hypot(*v.T)+1e-6;soll=(br[i]+br[j]);selbst=nr[i]==nr[j];w=(d<soll)&(~selbst|(np.abs(lf[i]-lf[j])*SCHRITT>soll*1.7))
        w&=(tief[i]==tief[j])|selbst
        # Strassen am gleichen Knoten dürfen sich dort natürlich nahe sein
        for s in(0,1):
            for u in(0,1):w&=~((anf[nr[i],s]==anf[nr[j],u])&~selbst&((lf[i] if s==0 else nn[i])<9)&((lf[j] if u==0 else nn[j])<9))
        i,j,v,d,soll=i[w],j[w],v[w],d[w],soll[w];f=v/d[:,None]*(soll-d)[:,None]*.16;F=np.zeros_like(P);Z=np.zeros(len(P));np.add.at(F,i,f);np.add.at(F,j,-f);np.add.at(Z,i,1);np.add.at(Z,j,1);F/=np.maximum(1,Z)[:,None]**.5
        lap=np.zeros_like(P);lap[1:-1]=(P[2:]+P[:-2])/2-P[1:-1];bi=np.zeros_like(P);bi[2:-2]=-(lap[1:-3]+lap[3:-1]-2*lap[2:-2])*.5
        kr=np.hypot(*lap.T);eng=np.clip((kr-SCHRITT**2/2/15)*2,0,1)[:,None] # enger als 15 m Radius: stärker glätten
        F+=(lap*(.10+.35*eng)+bi*.16+(U-P)*.004)*(1-G)+lap*G*.5*np.clip((kr-SCHRITT**2/2/11.5)*2,0,1)[:,None];l=np.hypot(*F.T);F*=np.minimum(1,1.6/np.maximum(l,1e-6))[:,None];P=P+F*frei[:,None];o=0
        for q in L:q[3]=P[o:o+len(q[3])];o+=len(q[3])
    for q in L:w=np.convolve(q[5]<.3,np.ones(5),'same')[:,None]/5*np.clip(np.minimum(np.arange(len(q[3])),np.arange(len(q[3]))[::-1])-3,0,4)[:,None]/4;q[3]=q[3]+(gaussian_filter1d(q[3],1.6,axis=0,mode='nearest')-q[3])*w
    return L

def pruefe(L):
    P=np.concatenate([q[3] for q in L]);nr=np.concatenate([np.full(len(q[3]),i) for i,q in enumerate(L)]);lf=np.concatenate([np.arange(len(q[3])) for q in L]);nn=np.concatenate([np.arange(len(q[3]))[::-1] for q in L]);b=cKDTree(P).query_pairs(19,output_type='ndarray')
    z=collections.Counter()
    for i,j in b:
        if nr[i]==nr[j] and abs(lf[i]-lf[j])>5:z[(nr[i],nr[i],lf[i]//10*10)]+=1
        elif nr[i]!=nr[j] and min(lf[i],nn[i])>8 and min(lf[j],nn[j])>8:z[(nr[i],nr[j],lf[i]//10*10)]+=1
    for i,q in enumerate(L):
        p=q[3];a=np.unwrap(np.arctan2(*np.diff(p,axis=0).T));r=SCHRITT/np.maximum(np.abs(np.diff(a)),1e-6);print(i,q[0],q[1],q[2],round(len(p)*SCHRITT),'m, engster Radius',round(r[6:-6].min(),1),'Knick <11:',int((r<11).sum()))
    print('zu nahe:',[(L[i][1]+'-'+L[i][2],L[j][1]+'-'+L[j][2],int(m),n) for(i,j,m),n in z.items()])

RASTER=16. # Abstand der Stützpunkte im Gelände
def welt(L,knoten):
    alle=np.concatenate([q[3] for q in L]);x0,y0=alle.min(0)-1300;x1,y1=alle.max(0)+1300;nx,ny=int((x1-x0)/RASTER)+1,int((y1-y0)/RASTER)+1
    H=hoehenbild();h_=lambda p:(H(p[...,0]/KX+LON0,p[...,1]/KY+LAT0)-BASIS)/HOCH
    X,Y=np.meshgrid(x0+np.arange(nx)*RASTER,y0+np.arange(ny)*RASTER);G=np.stack([X,Y],-1);A=h_(G);roh=A.copy();rahmen=shapely.box(x0,y0,x1,y1)
    def flaechen(tab,ist):
        for q in tab:
            if q['geometry'] and ist(q):
                g=shapely.transform(shapely.from_wkb(q['geometry']),lambda c:XY(c[:,0],c[:,1]))
                if g.area>0 and g.intersects(rahmen):yield q,shapely.make_valid(g.intersection(rahmen))
    teile=lambda g:[t for t in getattr(g,'geoms',[g]) if t.geom_type=='Polygon']
    def male(gs,n=1): # Flächen ins Raster zeichnen
        b=Image.new('L',(nx*n,ny*n));d=ImageDraw.Draw(b);f=lambda r:[((x-x0)/RASTER*n+n/2-.5,(y-y0)/RASTER*n+n/2-.5) for x,y in r.coords]
        for g in gs:
            for t in teile(g):
                if t.area<200:continue
                d.polygon(f(t.exterior),fill=255);[d.polygon(f(r),fill=0) for r in t.interiors]
        return np.asarray(b.resize((nx,ny),Image.BOX))>127
    seen=[]
    for q,g in flaechen(hole('theme=base/type=water/',['id','subtype','class','names']),lambda q:q['subtype'] in('lake','reservoir','water')):
        for t in teile(g):
            if t.area<2600:continue
            m=male([t]);
            if m.sum()<4:continue
            h=float(np.median(roh[m]))+.1;d=distance_transform_edt(m)*RASTER;A=np.where(m,h-np.minimum(9,.4+d*.07),np.where(distance_transform_edt(~m)<1.9,np.maximum(A,h+.9),A))
            t=shapely.Polygon(t.exterior).buffer(9).simplify(3);seen.append(dict(n=(q['names'] or {}).get('primary') or '',h=round(h,2),p=np.round(np.array(t.exterior.coords)[:-1]).astype(int).ravel().tolist()))
    wald=male([g for _,g in flaechen(hole('theme=base/type=land/',['id','subtype','class']),lambda q:q['subtype']=='forest')],3);ort=male([g for _,g in flaechen(hole('theme=base/type=land_use/',['id','subtype','class']),lambda q:q['subtype']=='residential')],3)
    art=np.where(ort,2,np.where(wald,1,0)).astype(np.uint8)
    glatt=gaussian_filter(A,.6);an=lambda p:map_coordinates(glatt,[(p[:,1]-y0)/RASTER,(p[:,0]-x0)/RASTER],order=1)
    ufer=np.full(A.shape,-1e3) # Strassen bleiben über dem Seespiegel
    for s in seen:
        m=male([shapely.Polygon(np.array(s['p']).reshape(-1,2)).buffer(20)]);ufer=np.where(m,np.maximum(ufer,s['h']+1.3),ufer)
    uf=lambda p:map_coordinates(ufer,[(p[:,1]-y0)/RASTER,(p[:,0]-x0)/RASTER],order=0)
    kh={k:max(float(an(z[None])[0]),float(uf(z[None])[0])) for k,z in knoten.items()};kanten=[]
    for a_,a,b,p,t,_ in L:
        n=len(p);tu=t>.5;iv=[];i=0
        while i<n:
            if tu[i]:
                j=i
                while j<n-1 and tu[j:j+5].any():j+=1
                if j-i>=7:iv.append([max(7,i),min(n-8,j)])
                i=j
            i+=1
        h=an(p);w=np.ones(n)
        if b=='pfaeffikon':iv=[] # die Quelle meldet hier einen Tunnel, den es nicht gibt
        for u,v in iv:h[u:v+1]=np.linspace(h[u],h[v],v-u+1)
        h=gaussian_filter1d(h,4,mode='nearest');lo=np.maximum(uf(p),-1e3)
        for _ in range(600): # Knoten eben, höchstens 13 Prozent Steigung
            h[:3]=kh[a];h[-3:]=kh[b];d=np.diff(h);z=np.clip(np.abs(d)-.13*SCHRITT,0,None)*np.sign(d)*.5;h[:-1]+=z;h[1:]-=z;h=np.maximum(h,lo)
        h=gaussian_filter1d(h,1.5,mode='nearest');h[:3]=kh[a];h[-3:]=kh[b];print(a_,a,b,'Höhe',round(h.min()),round(h.max()),'steilste',round(100*np.abs(np.diff(h)).max()/SCHRITT),'% Tunnel',iv)
        kanten.append(dict(a=list(knoten).index(a),b=list(knoten).index(b),art=a_,t=iv,p=np.round(np.c_[p,h]*10).astype(int).ravel().tolist()))
    J=dict(raster=[float(x0),float(y0),nx,ny,RASTER],knoten=[[ORTE[k][0],round(float(z[0]),1),round(float(z[1]),1),round(kh[k],1)] for k,z in knoten.items()],orte=[[n,*map(float,np.round(XY(a,b),0))] for k,(n,a,b) in ORTE.items() if k not in OHNE],kanten=kanten,seen=seen)
    # Dörfer am Hang: das Gelände rund um die Strasse etwas flacher legen, damit Häuser Platz haben
    Q=np.concatenate([q[3] for q in L]);QH=np.concatenate([np.array(k['p']).reshape(-1,3)[:,2]/10 for k in kanten]);baum=cKDTree(Q)
    for k,(r,b) in TERRASSE.items():
        z=XY(*ORTE[k][1:]);z=Q[baum.query(z)[1]];ab=np.hypot(X-z[0],Y-z[1]);d,i=baum.query(G);w=np.clip((r+45-ab)/45,0,1)*np.clip((b+45-d)/45,0,1);w=w*w*(3-2*w)
        A=A+w*(QH[i]+np.clip(A-QH[i],-.16*d,.16*d)-A);art[(ab<r)&(d<b)]=2
    neben=np.concatenate([q[3] for q in L if q[0]!='a']);bahn=np.concatenate([q[3] for q in L if q[0]=='a'])
    for o in J['orte']: # liegt ein Ort zwischen Autobahn und Landstrasse, gehört er an die Landstrasse
        z=np.array(o[1:]);d=np.hypot(*(neben-z).T);
        if np.hypot(*(bahn-z).T).min()<d.min()<130:o[1:]=map(float,np.round(neben[d.argmin()],0))
    for e in kanten:
        n=SCHILD.get((list(knoten)[e['a']],list(knoten)[e['b']],e['art']))
        if n:e['n']=n
    json.dump(J,open(os.path.join(ZIEL,'strassen.json'),'w'),ensure_ascii=False,separators=(',',':'))
    with open(os.path.join(ZIEL,'gelaende.bin'),'wb') as f:f.write(np.round(np.clip(A,-600,650)*50).astype('<i2').tobytes());f.write(art.tobytes())
    print('Raster',nx,ny,'Höhen',round(float(A.min())),round(float(A.max())),'Wald',round(float(wald.mean()),2),'Orte',round(float(ort.mean()),3),'Seen',len(seen))
    Image.fromarray((np.clip((A-A.min())/(A.max()-A.min()),0,1)*255).astype(np.uint8)[::-1]).save(os.path.join(ORDNER,'hoehen.png'))

if __name__=='__main__':
    roh=os.path.join(ORDNER,'wege.pkl')
    if not os.path.exists(roh):pickle.dump(strassennetz(),open(roh,'wb'))
    W=pickle.load(open(roh,'rb'));enden=collections.defaultdict(list)
    for(art,*n),(p,t) in zip(KANTEN,W):enden[n[0]].append((art,p[0]));enden[n[-1]].append((art,p[-1]))
    knoten={k:np.mean([p for a,p in v if a=='a'] or [p for a,p in v],0) for k,v in enden.items()}
    L=loese([(a,n[0],n[-1],p,t) for(a,*n),(p,t) in zip(KANTEN,W)],knoten);pruefe(L);pickle.dump((L,knoten),open(os.path.join(ORDNER,'netz.pkl'),'wb'))
    welt(L,knoten)
