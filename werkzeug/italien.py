"""Bereitet Italien für die Freie Fahrt auf: Amalfiküste, Küste von Tropea und das Bergdorf Grimaldi (Cosenza).

Aufruf: python3 werkzeug/italien.py [Arbeitsordner]    (gleiche Pakete und Quellen wie schweiz.py)
Ergebnis: welt/italien.json (Strassen, Knoten, Orte, Meer, Dorf) und welt/italien.bin (Höhen und Bodenart im Raster)

Zwei echte Ausschnitte liegen in einer Karte: Kalabrien an seinem Platz, die Amalfiküste näher herangerückt, so dass
Salerno dort liegt, wo sonst Paola wäre. SS18 und A2 sind darum zwischen Salerno und Kalabrien gekürzt.
Massstab 1:6 wie in der Schweiz. Rund um Grimaldi wächst er auf 1:1, damit die Gassen aus OpenStreetMap befahrbar sind.
"""
import sys,os,json,math,collections,pickle
import numpy as np,shapely,shapely.ops
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates,distance_transform_edt,label
import schweiz as s
from schweiz import RASTER,SCHRITT,HOCH
ORDNER=sys.argv[1] if len(sys.argv)>1 else '/tmp/italien'
KAL,AMA=(15.45,38.56,16.40,39.46),(14.33,40.54,14.92,40.76)
s.LON0,s.LAT0=16.0,39.0;KX=111320*math.cos(math.radians(39))/6;KXA=111320*math.cos(math.radians(40.6))/6;KY=111200/6
DORF=(16.2356,39.1425) # Mitte von Grimaldi
G0=np.array([(DORF[0]-16)*KX,(DORF[1]-39)*KY])
# Lupe: r (Karte 1:6) -> Abstand im Spiel. Innen sechsfach, aussen klingt die Verschiebung aus
_r=np.linspace(0,24000,48001);sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
LUPE=5.;_v=1+(LUPE-1)*(1-sm(95,230,_r));_R=np.r_[0,np.cumsum((_v[1:]+_v[:-1])/2*(_r[1]-_r[0]))];SCHUB=_R[-1]-_r[-1];_R=_r+(_R-_r)*(1-sm(600,5600,_r));assert (np.diff(_R)>0).all()
def lupe(p,hin=True):
    d=p-G0;r=np.hypot(d[...,0],d[...,1]);q=np.interp(r,_r,_R) if hin else np.interp(r,_R,_r);return G0+d*(q/np.maximum(r,1e-9))[...,None]
def xy_kal(lon,lat):return lupe(np.stack([(np.asarray(lon)-16)*KX,(np.asarray(lat)-39)*KY],-1))
AN=((16.055-16)*KX,(39.315-39)*KY) # hier liegt im Spiel der Punkt 14.87 / 40.60 am Golf von Salerno
def xy_ama(lon,lat):return lupe(np.stack([(np.asarray(lon)-14.87)*KXA+AN[0],(np.asarray(lat)-40.60)*KY+AN[1]],-1))
def zurueck(p): # Spiel -> Länge und Breite in beiden Ausschnitten
    q=lupe(p,False);return(q[...,0]/KX+16,q[...,1]/KY+39),((q[...,0]-AN[0])/KXA+14.87,(q[...,1]-AN[1])/KY+40.60)
def welcher(w):s.ORDNER=os.path.join(ORDNER,w);os.makedirs(s.ORDNER,exist_ok=True);s.BB,s.XY=(AMA,xy_ama) if w=='a' else (KAL,xy_kal)

ORTE_A=dict(sorrento=('Sorrento',14.3760,40.6262),santagata=("Sant'Agata",14.3735,40.6060),positano=('Positano',14.4840,40.6300),praiano=('Praiano',14.5260,40.6120),conca=('Conca dei Marini',14.5730,40.6180),
 amalfi=('Amalfi',14.6030,40.6335),ravello=('Ravello',14.6120,40.6520),chiunzi=('Valico di Chiunzi 656 m',14.6190,40.7190),minori=('Minori',14.6270,40.6490),maiori=('Maiori',14.6410,40.6480),
 cetara=('Cetara',14.7010,40.6470),vietri=('Vietri sul Mare',14.7280,40.6720),salerno=('Salerno',14.7680,40.6765),so=(None,14.8560,40.6200),sa=(None,14.8450,40.6720))
ORTE_K=dict(capo=('Capo Vaticano',15.8370,38.6290),tropea=('Tropea',15.8975,38.6745),zambrone=('Zambrone',15.9900,38.7120),briatico=('Briatico',16.0310,38.7240),vibo=('Vibo Marina',16.1250,38.7170),pizzo=('Pizzo',16.1620,38.7350),
 pizzoa=('Autostrada Pizzo',16.2120,38.7680),lamezia=('Lamezia Terme',16.2370,38.9200),falerna=('Falerna Marina',16.1230,39.0200),campora=('Campora San Giovanni',16.0905,39.0790),amantea=('Amantea',16.0760,39.1330),aiello=('Aiello Calabro',16.1660,39.1180),altilia=('Autostrada Altilia',16.2480,39.1040),
 malito=('Malito',16.2479,39.1542),domanico=('Domanico',16.2060,39.2170),cosenza=('Cosenza',16.2450,39.2900),fiumefreddo=('Fiumefreddo Bruzio',16.0650,39.2370),sanlucido=('San Lucido',16.0550,39.2850),
 # Grimaldi: Knoten und Gassen
 gnord=('Grimaldi',16.23770,39.14325),gwest=('Grimaldi Corso Trento',16.23370,39.14225),gmitte=('Grimaldi Corso Umberto',16.23430,39.14130),gplatz=('Grimaldi Via Mileti',16.23560,39.14335),gost=('Grimaldi Via Aldo Moro',16.23815,39.14155),gsued=('Grimaldi Via Fontana',16.23350,39.13760),
 fontana=(None,16.23455,39.1400),lachetta=(None,16.23640,39.14200),roma=(None,16.23440,39.14310))
KANTEN_A=[k.split() for k in ['p sorrento santagata positano','h sorrento positano','h positano praiano conca amalfi','h amalfi minori maiori','p amalfi ravello chiunzi maiori','h maiori cetara vietri salerno','h salerno so','a salerno sa']]
KANTEN_K=[k.split() for k in """h capo tropea
h tropea zambrone briatico vibo pizzo
h pizzo pizzoa
h pizzoa lamezia falerna
h falerna campora
h campora amantea
h amantea fiumefreddo sanlucido
a pizzoa falerna
a falerna altilia
a altilia cosenza
p campora aiello gsuedwest
p altilia gsued
p malito domanico cosenza
p gnord malito
d gnord gplatz
d gplatz gmitte
d gmitte gsuedwest
d gost gnord
d gsued gost
d gmitte fontana gsued
d gplatz lachetta gost""".split('\n')]
ORTE_K['gsuedwest']=('Grimaldi Via Silvagni',16.23080,39.14120);del ORTE_K['gwest'],ORTE_K['roma']
NAME={'gnord':'Grimaldi','pizzoa':'Pizzo A2','altilia':'Altilia-Grimaldi A2'} # Knoten ohne eigenen Ort heissen auf den Wegweisern so
ZEIG={'capo','tropea','zambrone','briatico','vibo','pizzo','lamezia','falerna','campora','amantea','aiello','malito','domanico','cosenza','fiumefreddo','sanlucido','gmitte'}
s.ABSTAND.clear();s.ABSTAND.update({k:22 for k in ORTE_K if k[0]=='g'},falerna=170,pizzoa=170,altilia=120,cosenza=150)

def netz():
    W,K=[],[]
    for w,o,k in(('k',ORTE_K,KANTEN_K),('a',ORTE_A,KANTEN_A)):
        welcher(w);s.ORTE=o;s.KANTEN=k;s.FEST={};W+=s.strassennetz();K+=k
    # SS18 und A2 über die Lücke zwischen den Ausschnitten führen, die A2 im Tunnel durch die Küstenkette
    def verbinde(i,j,art,a,b,tunnel):
        (p,t),(q,u)=W[i],W[j];q,u=q[::-1],u[::-1];z=np.linspace(p[-1],q[0],40)[1:-1];e=q[0]-p[-1];z=z+np.outer(np.sin(np.linspace(0,3*math.pi,40)[1:-1])*(110 if tunnel else 0),[-e[1],e[0]]/np.hypot(*e));W[i]=(np.vstack([p,z,q]),np.r_[t,np.full(len(z),float(tunnel)),u]);K[i]=[art,a,b];K[j]=None
    f=lambda *n:next(i for i,k in enumerate(K) if k and k[1]==n[0] and k[-1]==n[1])
    i,j=f('amantea','sanlucido'),f('salerno','so');p=W[i][0];verbinde(i,j,'h','amantea','salerno',0)
    c,j=W[f('altilia','cosenza')][0][-1],f('salerno','sa');K.append(['a','cosenza','salerno']);W.append((np.array([c,c+[-60,25]]),np.zeros(2)));verbinde(len(K)-1,j,'a','cosenza','salerno',1)
    # der Corso Umberto zweigt direkt vom Corso Trento ab, der kürzeste Weg im Netz führt sonst im Kreis
    i=next(i for i,k in enumerate(K) if k and k[1]=='gmitte' and k[-1]=='gsued');p,t_=W[i];z=xy_kal(*ORTE_K['fontana'][1:]);q=int(np.hypot(*(p-z).T).argmin());W[i]=(np.vstack([p[:1],p[q:]]),np.r_[t_[:1],t_[q:]])
    return[(k,w) for k,w in zip(K,W) if k]

anteil=lambda c,d:(1-sm(14.80,14.92,c))*sm(40.545,40.60,d) # wie weit die Amalfiküste gilt
def gelaende():
    alle=np.array([xy_ama(a,b) for a in(14.31,14.6,14.9) for b in(40.56,40.65,40.735)]+[xy_kal(a,b) for a in(15.80,16.1,16.345) for b in(38.585,39.0,39.33)])
    x0,y0=alle.min(0);x1,y1=alle.max(0);nx,ny=int((x1-x0)/RASTER)+1,int((y1-y0)/RASTER)+1;return x0,y0,nx,ny

def haeuser(L,strassen,bauten,an):
    """Häuser von Grimaldi: die in OpenStreetMap gezeichneten Gebäude an ihrem Platz, dazu Häuserzeilen entlang aller echten Gassen."""
    from scipy.spatial import cKDTree
    P=np.concatenate([q[3] for q in L]);B=np.concatenate([np.full(len(q[3]),{'a':25,'h':5.,'p':4.6,'d':3.9}[q[0]]) for q in L]);T=cKDTree(P);kn=[KNOTEN_XY[k] for k in KNOTEN_XY if k[0]=='g'];aus=[];form=[];rng=np.random.default_rng(3)
    def rechteck(x,y,r,w,d):c,z=math.cos(r),math.sin(r);return shapely.Polygon([(x+a*c-b*z,y+a*z+b*c) for a,b in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))])
    def frei(g,rand,luft):
        c=np.array(g.centroid.coords[0]);l=[shapely.Point(P[i]).distance(g)-B[i] for i in T.query_ball_point(c,40)]
        return(not l or min(l)>rand)and all(shapely.Point(k).distance(g)>18 for k in kn)and not any(f.distance(g)<luft for f in form)
    for q in bauten:
        g=shapely.transform(shapely.from_wkb(q['geometry']),lambda c:xy_kal(c[:,0],c[:,1]));m=g.minimum_rotated_rectangle;e=np.array(m.exterior.coords)[:4];a,b=e[1]-e[0],e[2]-e[1];w,d=np.hypot(*a),np.hypot(*b);r=math.atan2(a[1],a[0]);c=np.array(m.centroid.coords[0]);n=(q['names'] or {}).get('primary') or ''
        if np.hypot(*(c-G0))>420 or w*d<20:continue
        w,d=max(9 if n else 6,w),max(9 if n else 6,d)
        for v in range(1400): # auf die Strasse geraten: der nächste freie Platz in einer Spirale
            z=c+v**.5*1.1*np.array([math.cos(v*2.4),math.sin(v*2.4)]);g=rechteck(*z,r,w,d)
            if frei(g,1.4,.3):c=z;break
        else:print('kein Platz',n,round(w),round(d));continue
        form.append(g);aus.append([*c,r,w,d,3 if w*d>150 else 2,n])
    n0=len(aus)
    for li,br,ziel in strassen:
        l=shapely.LineString(li);s_=2.
        while s_<l.length-2:
            vor=0
            for seite in(1,-1):
                w,d=rng.uniform(7.5,12),rng.uniform(7.5,10.5);a,b=[np.array(l.interpolate(min(l.length,s_+x)).coords[0]) for x in(0,w)];t=b-a;t=t/(np.hypot(*t)+1e-6);n=np.array([-t[1],t[0]])*seite
                for ab in(1.2,2.6,4.5):
                    c=(a+b)/2+n*(br+ab+d/2);g=rechteck(*c,math.atan2(t[1],t[0]),w,d)
                    if np.hypot(*(c-G0))<430 and frei(g,1.2,.12):
                        form.append(g);r=math.atan2(-n[1],-n[0])-math.pi/2 # +y des Hauses... Front zur Gasse
                        aus.append([*c,r+math.pi,w,d,int(rng.choice([2,2,3,3,3,4]) if np.hypot(*(c-G0))<260 else rng.choice([1,2,2,3])),'']);vor=max(vor,w);break
            s_+=vor+.25 if vor else 3
    print('Häuser in Grimaldi:',n0,'aus OpenStreetMap,',len(aus)-n0,'entlang der Gassen')
    return[[round(float(h[0]),1),round(float(h[1]),1),round(float(h[2]),3),round(float(h[3]),1),round(float(h[4]),1),h[5],h[6]] for h in aus]

def welt(L,knoten):
    x0,y0,nx,ny=gelaende();x1,y1=x0+(nx-1)*RASTER,y0+(ny-1)*RASTER;rahmen=shapely.box(x0,y0,x1,y1);X,Y=np.meshgrid(x0+np.arange(nx)*RASTER,y0+np.arange(ny)*RASTER);G=np.stack([X,Y],-1)
    welcher('k');HK=s.hoehenbild(11);welcher('g');s.BB=(16.17,39.08,16.31,39.20);HG=s.hoehenbild(13);welcher('a');HA=s.hoehenbild(11);H0=float(HK(np.array([DORF[0]]),np.array([DORF[1]]))[0])
    def h_(p):
        (a,b),(c,d)=zurueck(p);A=HA(c,d);g=anteil(c,d);R=np.hypot(*np.moveaxis(p-G0,-1,0));k=HK(a,b);k=np.where((a>16.18)&(a<16.30)&(b>39.09)&(b<39.19),HG(a,b),k);l=1-sm(420,900,R);k=k/HOCH+l*(k-H0)*(1/2.6-1/HOCH);return k*(1-g)+A/HOCH*g
    A=h_(G)
    def flaechen(typ,ist):
        for w in'ka':
            welcher(w)
            for q in s.hole(typ,['id','subtype','class']+(['names'] if 'water' in typ else [])):
                if q['geometry'] and ist(q):
                    g=shapely.transform(shapely.segmentize(shapely.from_wkb(q['geometry']).intersection(shapely.box(*s.BB).buffer(.25 if 'water' in typ else 0,join_style='mitre')),.004),lambda c:s.XY(c[:,0],c[:,1]))
                    if g.area>0 and g.intersects(rahmen):yield w,shapely.make_valid(g).intersection(rahmen)
    teile=lambda g:[t for t in getattr(g,'geoms',[g]) if t.geom_type=='Polygon']
    def male(gs,n=3,roh=False):
        b=Image.new('L',(nx*n,ny*n));d=ImageDraw.Draw(b);f=lambda r:[((x-x0)/RASTER*n+n/2-.5,(y-y0)/RASTER*n+n/2-.5) for x,y in r.coords]
        for g in gs:
            for t in teile(g):
                if t.area>60:d.polygon(f(t.exterior),fill=255);[d.polygon(f(r),fill=0) for r in t.interiors]
        return np.asarray(b.resize((nx,ny),Image.BOX))>127
    (a,b),(c,d)=zurueck(G);oz={'k':[],'a':[]};[oz[w].append(g) for w,g in flaechen('theme=base/type=water/',lambda q:q['subtype']=='ocean')]
    ab=lambda m:np.clip(distance_transform_edt(m)-distance_transform_edt(~m),-60,60);g=anteil(c,d);meer=gaussian_filter(np.where(c>14.99,0,g)*ab(male(oz['a']))+(1-np.where(c>14.99,0,g))*ab(male(oz['k'])),.7)>0 # die beiden Küstenlinien gehen ineinander über
    lb,n=label(meer);gr=np.bincount(lb.ravel());meer=meer&(gr[lb]>400);lb,n=label(~meer);gr=np.bincount(lb.ravel());meer=meer|((~meer)&(gr[lb]<12))
    meer&=~male([shapely.LineString(q[3]).buffer(20) for q in L]) # Strassen am Ufer bekommen Land
    dm=distance_transform_edt(meer)*RASTER;dl=distance_transform_edt(~meer)*RASTER;A=np.where(meer,-np.minimum(9,.5+dm*.07),np.maximum(A,.7+np.minimum(dl,200)*.012))
    wald=male([g for _,g in flaechen('theme=base/type=land/',lambda q:q['subtype'] in('forest','shrub'))]);ort=male([g for _,g in flaechen('theme=base/type=land_use/',lambda q:q['subtype']=='residential')]);hain=male([g for _,g in flaechen('theme=base/type=land_use/',lambda q:q['class'] in('orchard','vineyard'))])
    art=np.where(meer,0,np.where(ort,2,np.where(hain,3,np.where(wald,1,0)))).astype(np.uint8);art[np.hypot(X-G0[0],Y-G0[1])<470]=np.where(art==2,0,art)[np.hypot(X-G0[0],Y-G0[1])<470] # im Dorf stehen die Häuser einzeln in der Liste
    glatt=gaussian_filter(A,.6);an=lambda p:map_coordinates(glatt,[(p[:,1]-y0)/RASTER,(p[:,0]-x0)/RASTER],order=1);kh={k:max(1.6,float(an(z[None])[0])) for k,z in knoten.items()};kanten=[];namen=list(knoten)
    for a_,a,b,p,t,_ in L:
        n=len(p);h=an(p);tu=t>.5;iv=[];i=0;lang=dict(a=7,h=9,p=9,d=99)[a_]
        while i<n:
            if tu[i]:
                j=i
                while j<n-1 and tu[j:j+5].any():j+=1
                if j-i>=lang:iv.append([max(9,i),min(n-10,j)])
                i=j
            i+=1
        ez=[]
        if a_=='a' and b=='salerno' or a_=='a' and a=='salerno': # erfundenes Verbindungsstück: der Berg entscheidet, wo Tunnel sind
            f=gaussian_filter1d(h,34,mode='nearest');m=h-f>6;m=np.convolve(m,np.ones(9),'same')>0;m[:12]=m[-12:]=False;e=np.diff(np.r_[0,m.astype(int),0]);iv=[[int(u),int(v)-1] for u,v in zip(np.nonzero(e==1)[0],np.nonzero(e==-1)[0]) if v-u>=12];h=f
        for u,v in iv: # nur wo wirklich Berg darüber liegt
            if a_!='a' and h[u:v+1].max()-np.interp(np.arange(u,v+1),[u,v],[h[u],h[v]]).max()<3:continue
            h[u:v+1]=np.linspace(h[u],h[v],v-u+1);ez.append([u,v])
        h=gaussian_filter1d(h,4 if a_!='d' else 2,mode='nearest');lo=np.full(n,1.5)
        for _ in range(600):
            h[:3]=kh[a];h[-3:]=kh[b];d=np.diff(h);z=np.clip(np.abs(d)-.13*SCHRITT,0,None)*np.sign(d)*.5;h[:-1]+=z;h[1:]-=z;h=np.maximum(h,lo)
        h=gaussian_filter1d(h,1.5,mode='nearest');h[:3]=kh[a];h[-3:]=kh[b];print(a_,a,b,round(n*SCHRITT),'m Höhe',round(h.min()),round(h.max()),'steilste',round(100*np.abs(np.diff(h)).max()/SCHRITT),'% Tunnel',ez,'über Wasser',int(meer[np.round((p[:,1]-y0)/RASTER).astype(int),np.round((p[:,0]-x0)/RASTER).astype(int)].sum()))
        kanten.append(dict(a=namen.index(a),b=namen.index(b),art=a_,t=ez,p=np.round(np.c_[p,h]*10).astype(int).ravel().tolist()))
    # Umriss des Meers nur für die Karten, im Spiel ist das Meer eine Ebene auf Höhe 0
    u=shapely.unary_union([shapely.box(x0+i*RASTER-8,y0+j*RASTER-8,x0+(k)*RASTER-8,y0+j*RASTER+8) for j in range(ny) for i,k in laeufe(meer[j])]).simplify(14);um=[np.round(np.array(t.exterior.coords)[:-1]).astype(int).ravel().tolist() for t in teile(u) if t.area>20000]
    welcher('k');dl=[]
    for q in s.hole('theme=transportation/type=segment/',['id','subtype','class']):
        if q['subtype']=='road' and q['class'] in('primary','tertiary','unclassified','residential','service') and q['subclass'] not in('driveway','parking_aisle'):
            g=shapely.from_wkb(q['geometry']);m=g.centroid
            if abs(m.x-DORF[0])<.0065 and abs(m.y-DORF[1])<.0055:c=np.array(g.coords);dl.append((xy_kal(c[:,0],c[:,1]),1.7,0))
    welcher('g');s.BB=(16.215,39.125,16.255,39.155);bau=[q for q in s.hole('theme=buildings/type=building/',['id','height','num_floors','class','subtype','names','sources'])]
    hs=haeuser(L,[(q[3],{'p':5.4,'d':4.5}[q[0]],1) for q in L if q[0] in'pd']+dl,bau,an)
    orte=[[ORTE_K[k][0],*xy_kal(*ORTE_K[k][1:])] for k in ORTE_K if k in ZEIG]+[[v[0],*xy_ama(*v[1:])] for k,v in ORTE_A.items() if v[0]];orte=[['Grimaldi' if o[0]=='Grimaldi Corso Umberto' else o[0],round(float(o[1])),round(float(o[2]))] for o in orte]
    nm=lambda k:NAME.get(k) or (ORTE_K.get(k) or ORTE_A[k])[0]
    marken=dict(isola=xy_kal(15.8950,38.6795),amalfi=xy_ama(14.6029,40.6345),positano=xy_ama(14.4875,40.6283),pizzo=xy_kal(16.1590,38.7350))
    J=dict(raster=[float(x0),float(y0),nx,ny,RASTER],knoten=[[nm(k),round(float(z[0]),1),round(float(z[1]),1),round(kh[k],1)] for k,z in knoten.items()],orte=orte,kanten=kanten,seen=[],meer=um,dorf=hs,dorfmitte=[*map(round,map(float,G0)),430],marken={k:[*map(round,map(float,v))] for k,v in marken.items()})
    json.dump(J,open(os.path.join(s.ZIEL,'italien.json'),'w'),ensure_ascii=False,separators=(',',':'))
    with open(os.path.join(s.ZIEL,'italien.bin'),'wb') as f:f.write(np.round(np.clip(A,-600,650)*50).astype('<i2').tobytes());f.write(art.tobytes())
    print('Raster',nx,ny,'Höhen',round(float(A.min())),round(float(A.max())),'Wald',round(float(wald.mean()),2),'Haine',round(float(hain.mean()),3),'Orte',round(float(ort.mean()),3),'Meer',round(float(meer.mean()),2))
    bild(L,A,art,meer,x0,y0,hs)
def laeufe(z):d=np.diff(np.r_[0,z.astype(int),0]);return zip(np.nonzero(d==1)[0],np.nonzero(d==-1)[0])
def bild(L,A,art,meer,x0,y0,hs): # Übersicht zum Prüfen
    F=np.zeros(A.shape+(3,));F[:]=(170,190,130);F[art==1]=(110,140,90);F[art==2]=(205,180,160);F[art==3]=(190,200,90);gy,gx=np.gradient(A);F*=np.clip(1-(gx-gy)*.06,.4,1.3)[...,None];F[meer]=(90,150,190);n=2
    b=Image.fromarray(np.clip(F,0,255).astype(np.uint8)).resize((A.shape[1]*n,A.shape[0]*n));d=ImageDraw.Draw(b)
    for q in L:d.line([((x-x0)/RASTER*n,(y-y0)/RASTER*n) for x,y in q[3]],fill=dict(a=(255,120,0),h=(200,0,0),p=(0,0,0),d=(120,0,160))[q[0]],width=2)
    b.transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(ORDNER,'karte.png'))
    k=1.8;b=Image.new('RGB',(1600,1600),'#cfd8b0');d=ImageDraw.Draw(b);f=lambda x,y:((x-G0[0])*k+800,800-(y-G0[1])*k)
    for q in L:d.line([f(*p) for p in q[3]],fill='#555',width=int(k*(8.6 if q[0]=='p' else 7.4)))
    for x,y,r,w,t,e,nn in hs:
        c,z=math.cos(r),math.sin(r);d.polygon([f(x+a*c-b_*z,y+a*z+b_*c) for a,b_ in((-w/2,-t/2),(w/2,-t/2),(w/2,t/2),(-w/2,t/2))],fill='#c33' if nn else '#c96',outline='#420')
        if nn:d.text(f(x,y),nn,fill='#000')
    b.save(os.path.join(ORDNER,'dorf.png'))

KNOTEN_XY={}
if __name__=='__main__':
    os.makedirs(ORDNER,exist_ok=True);roh=os.path.join(ORDNER,'wege.pkl')
    if not os.path.exists(roh):pickle.dump(netz(),open(roh,'wb'))
    K=pickle.load(open(roh,'rb'));enden=collections.defaultdict(list)
    for(art,*n),(p,t) in K:enden[n[0]].append((art,p[0]));enden[n[-1]].append((art,p[-1]))
    knoten={k:np.mean([p for a,p in v if a=='a'] or [p for a,p in v],0) for k,v in enden.items()};KNOTEN_XY.update(knoten);nz=os.path.join(ORDNER,'netz.pkl')
    if not os.path.exists(nz):L=s.loese([(a,n[0],n[-1],p,t) for(a,*n),(p,t) in K],knoten);s.pruefe(L);pickle.dump(L,open(nz,'wb'))
    welt(pickle.load(open(nz,'rb')),knoten)
