"""Bereitet Venedig für die Freie Fahrt auf: echte Kanäle, Häuser und Brücken im Massstab 1:1.

Aufruf: python3 werkzeug/venedig.py [Arbeitsordner]    (gleiche Pakete wie schweiz.py, dazu nichts Weiteres)
Ergebnis: welt/venedig.json (Netz der Kanäle, Inseln, Häuser, Brücken, Orte) und welt/venedig.bin
(mit gzip gepackt: Abstand zum Ufer pro 2 m, in Viertelmetern, Wasser positiv, Zeilen als Differenzen)

Quelle: Overture Maps (aus OpenStreetMap, Lizenz ODbL). Häuser ohne Höhenangabe bekommen eine geschätzte Höhe.
"""
import sys,os,json,math,gzip,collections
import numpy as np,shapely,shapely.ops
from shapely import STRtree
from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt,map_coordinates
import schweiz as s
s.ORDNER=ORDNER=sys.argv[1] if len(sys.argv)>1 else '/tmp/venedig';os.makedirs(ORDNER,exist_ok=True)
s.BB=(12.300,45.415,12.372,45.452);KX=111320*math.cos(math.radians(45.434))
BOX=(-2560,-1560,2300,1700);RASTER=2;SCHMAL=1.75 # kein Kanal ist enger als 3.5 m, sonst passt das Speedboot nicht durch
xy=lambda c:np.stack([(c[:,0]-12.336)*KX,(c[:,1]-45.434)*111200],-1)
ort=lambda lon,lat:xy(np.array([[lon,lat]]))[0]
form=lambda q:shapely.make_valid(shapely.transform(shapely.from_wkb(q['geometry']),xy))
rahmen=shapely.box(*BOX);teile=lambda g:[t for t in getattr(g,'geoms',[g]) if t.geom_type=='Polygon' and t.area>0]
rund=lambda c:np.round(np.asarray(c)*10).astype(int)
def kette(c): # erster Punkt ganz, danach Schritte, in Dezimetern
    c=rund(c);return np.vstack([c[:1],np.diff(c,axis=0)]).ravel().tolist()
ORTE=[('Canal Grande',12.3318,45.4367),('Rialto',12.3359,45.4380),('San Marco',12.3400,45.4325),('Accademia',12.3289,45.4316),('Salute',12.3350,45.4313),('Santa Lucia',12.3222,45.4405),('Cannaregio',12.3262,45.4450),('Arsenale',12.3498,45.4333),
 ('Giudecca',12.3292,45.4268),('San Giorgio',12.3433,45.4302),('San Polo',12.3295,45.4372),('Dorsoduro',12.3254,45.4322),('Fondamente Nove',12.3432,45.4412),('Castello',12.3478,45.4372),("Sant'Elena",12.3622,45.4262),('San Michele',12.3462,45.4458),('Lagune Süd',12.3420,45.4215),('Tronchetto',12.3090,45.4400)]

W=s.hole('theme=base/type=water/',['id','subtype','class','names']);H=s.hole('theme=buildings/type=building/',['id','height','num_floors','class','subtype','names']);G=s.hole('theme=transportation/type=segment/',['id','subtype','class','names','road_flags'])
flaeche=shapely.union_all([form(w) for w in W if w['class'] not in('swimming_pool','pond') and 'Polygon' in form(w).geom_type]).intersection(rahmen.buffer(60))
linien=[l for w in W if w['subtype']=='canal' and w['class']=='canal' for l in [form(w)] if l.geom_type=='LineString']

# ---------- Netz: gemeinsame Punkte der Kanallinien sind Knoten ----------
P={};nb=collections.defaultdict(set);name=lambda p:(round(p[0],1),round(p[1],1))
for l in linien:
    c=[name(p) for p in l.coords]
    for a,b in zip(c,c[1:]):
        if a!=b and rahmen.contains(shapely.LineString([a,b])):nb[a].add(b);nb[b].add(a)
def weg(a,b):nb[a].discard(b);nb[b].discard(a)
for a in list(nb): # was quer über Land führt, zählt nicht
    for b in list(nb[a]):
        g=shapely.LineString([a,b]);u=g.difference(flaeche).length
        if u>14:weg(a,b)
def verbinde(): # lose Enden an die nächste andere Linie hängen
    for a in [a for a in nb if len(nb[a])==1]:
        b=next(iter(nb[a]));best=None
        for p in list(nb):
            for q in list(nb[p]):
                if p<q and a not in(p,q) and b not in(p,q):
                    z=shapely.LineString([p,q]);d=z.distance(shapely.Point(a))
                    if d<40 and(best is None or d<best[0]):best=(d,p,q,z)
        if best and best[0]>.05:
            _,p,q,z=best;m=name(z.interpolate(z.project(shapely.Point(a))).coords[0])
            if shapely.LineString([a,m]).difference(flaeche).length<2 if a!=m else True:
                if m not in(p,q):weg(p,q);nb[p].add(m);nb[m].add(p);nb[q].add(m);nb[m].add(q)
                if a!=m:nb[a].add(m);nb[m].add(a)
verbinde()
seen=set();gross=[] # grösstes zusammenhängendes Stück
for a in list(nb):
    if a in seen:continue
    st=[a];k={a}
    while st:
        for v in nb[st.pop()]:
            if v not in k:k.add(v);st.append(v)
    seen|=k
    if len(k)>len(gross):gross=k
nb={a:nb[a] for a in gross}
def kanten():
    kn=[a for a in nb if len(nb[a])!=2];l=[];da=set()
    for a in kn:
        for b in nb[a]:
            if(a,b) in da:continue
            w=[a,b]
            while len(nb[w[-1]])==2:w.append(next(x for x in nb[w[-1]] if x!=w[-2]))
            da.add((w[-1],w[-2]));da.add((a,b));l.append(w)
    return l
while True: # kurze Stummel weg
    kurz=[w for w in kanten() if shapely.LineString(w).length<30 and(len(nb[w[0]])==1 or len(nb[w[-1]])==1)]
    if not kurz:break
    for w in kurz:
        for a,b in zip(w,w[1:]):weg(a,b)
    nb={a:v for a,v in nb.items() if v}
L=kanten();knoten=sorted({w[0] for w in L}|{w[-1] for w in L});print(len(knoten),'Knoten',len(L),'Kanäle',round(sum(shapely.LineString(w).length for w in L)/1000,1),'km')

# ---------- Wasser und Land ----------
def glaette(w): # Ecken der Mittellinie runden, Endpunkte bleiben
    c=np.array(shapely.segmentize(shapely.LineString(w),4).coords)
    for _ in range(3):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
    return c
B=[glaette(w) for w in L];wasser=shapely.union_all([flaeche]+[shapely.LineString(c).buffer(SCHMAL) for c in B]).buffer(.4,join_style='mitre').buffer(-.4,join_style='mitre').intersection(rahmen.buffer(60))
land=[shapely.Polygon(t.exterior,[r for r in t.interiors if shapely.Polygon(r).area>30]).simplify(.3) for t in teile(rahmen.buffer(60).difference(wasser)) if t.area>25];LAND=shapely.union_all(land)
def raster(g):
    n=4;nx,ny=(BOX[2]-BOX[0])//RASTER+1,(BOX[3]-BOX[1])//RASTER+1;b=Image.new('L',(nx*n,ny*n));d=ImageDraw.Draw(b);f=lambda r:[((x-BOX[0])/RASTER*n+n/2-.5,(y-BOX[1])/RASTER*n+n/2-.5) for x,y in r.coords]
    for t in teile(g):
        d.polygon(f(t.exterior),fill=1)
        for r in t.interiors:d.polygon(f(r),fill=0)
    m=np.asarray(b)>0;q=(distance_transform_edt(~m)-distance_transform_edt(m))*RASTER/n;return q.reshape(ny,n,nx,n)[:,1:3,:,1:3].mean((1,3)),nx,ny
def mitte(): # Mittellinie in die Mitte des Wassers schieben, wo der Kanal schmal ist
    for c in B:
        for _ in range(25):
            e=.6;g=np.stack([an(c+[e,0])-an(c-[e,0]),an(c+[0,e])-an(c-[0,e])],-1);v=an(c);m=(v<7)&(np.arange(len(c))>0)&(np.arange(len(c))<len(c)-1);c[m]+=g[m]/(np.hypot(*g[m].T)[:,None]+.4)*.12
        c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
A,nx,ny=raster(LAND);an=lambda p:map_coordinates(A,[(p[:,1]-BOX[1])/RASTER,(p[:,0]-BOX[0])/RASTER],order=1,mode='nearest');mitte()
# die verschobenen Linien nochmals freiräumen
gang=shapely.union_all([shapely.LineString(c).buffer(2.15) for c in B]);wasser=shapely.union_all([wasser,gang]);land=[shapely.Polygon(t.exterior,[r for r in t.interiors if shapely.Polygon(r).area>30]).simplify(.2) for t in teile(LAND.difference(gang)) if t.area>25];LAND=shapely.union_all(land)
A,nx,ny=raster(LAND)
# das Raster ist gröber als die engsten Kanäle: entlang der Mittellinie bleibt die Fahrrinne sicher offen
gx,gy=np.meshgrid(BOX[0]+np.arange(nx)*RASTER,BOX[1]+np.arange(ny)*RASTER);D,_=cKDTree(np.concatenate([np.array(shapely.segmentize(shapely.LineString(c),.5).coords) for c in B])).query(np.stack([gx.ravel(),gy.ravel()],-1),distance_upper_bound=4);A=np.maximum(A,2.35-D.reshape(A.shape))
Q=np.clip(np.round(A*4),-127,127).astype(np.int8)
breit=[an(c) for c in B];alle=np.concatenate(breit);print('halbe Breite: 5, 25, 50, 75 %',np.percentile(alle,[5,25,50,75]).round(1),'kleinste',alle.min().round(2))

# ---------- Häuser ----------
rng=np.random.default_rng(5);haus=[]
WAHR={'campanile':ort(12.33903,45.43405),'basilika':ort(12.33975,45.43455),'palast':ort(12.34040,45.43370),'salute':ort(12.33467,45.43060),'giorgio':ort(12.34325,45.42935),'redentore':ort(12.33225,45.42480)}
weg_=[(WAHR['campanile'],10),(WAHR['basilika'],22),(WAHR['palast'],24),(WAHR['salute'],20),(WAHR['giorgio'],20),(WAHR['redentore'],18)]
for q in H:
    if q['class']in('roof','hut','kiosk') :continue
    g=form(q)
    for t in teile(g):
        if not rahmen.contains(t):continue
        c=np.array(t.centroid.coords[0])
        if any(np.hypot(*(c-p))<r for p,r in weg_):continue
        t=shapely.Polygon(t.exterior).difference(wasser.intersection(t.buffer(5)).buffer(.12)).simplify(.35)
        for u in teile(t):
            if u.area<18:continue
            e=q['height'] or (q['num_floors'] or 0)*3.3;kirche=q['class'] in('church','cathedral','chapel','basilica')
            h=float(e) if e and e>3 else 15. if kirche and u.area>250 else float(rng.choice([6.6,9.9,9.9,13.2,13.2,16.5])) if u.area>45 else 4.2;h=min(h,30)
            haus.append((np.array(shapely.geometry.polygon.orient(u).exterior.coords)[:-1],h,1 if kirche else 0))
print(len(haus),'Häuser',sum(len(h[0]) for h in haus),'Ecken')

# ---------- Brücken: Stücke der Fusswege mit dem Vermerk is_bridge ----------
bruecken=[];MB=[shapely.LineString(c) for c in B];MT=STRtree(MB)
def spann(m,d): # Ufer auf beiden Seiten suchen
    w=np.arange(0,45,.25);f=lambda s:next((x for x,v in zip(w,an(m+np.outer(w*s,d))) if v<0),None);return f(1),f(-1)
def dazu(m,d,n=0):
    a,b=spann(m,d)
    if a is None or b is None or a+b<2 or any(np.hypot(*(m-o[0]))<(5 if not o[3] else 26) for o in bruecken):return
    bruecken.append((m+d*(a-b)/2,math.atan2(d[1],d[0]),float(a+b),n))
for n,(lo,la) in enumerate([(12.33594,45.43799),(12.32892,45.43163),(12.32278,45.44117),(12.31946,45.43884)]): # Rialto, Accademia, Scalzi, Calatrava
    p=ort(lo,la);l=MB[min(range(len(MB)),key=lambda i:MB[i].distance(shapely.Point(p))+(99 if np.median(breit[i])<9 else 0))];q=l.project(shapely.Point(p));m=np.array(l.interpolate(q).coords[0]);t=np.array(l.interpolate(q+4).coords[0])-np.array(l.interpolate(q-4).coords[0]);t/=np.hypot(*t);dazu(m,np.array([-t[1],t[0]]),n+1)
for q in G:
    if q['subtype']!='road' or not q['road_flags']:continue
    l=form(q)
    for r in q['road_flags']:
        if 'is_bridge' not in r['values']:continue
        z=shapely.ops.substring(l,*(r['between'] or (0,1)),normalized=True)
        for i in MT.query(z,'intersects'):
            x=z.intersection(MB[i])
            for x in getattr(x,'geoms',[x]):
                if x.geom_type!='Point':continue
                m=np.array(x.coords[0]);k=z.project(x);d=np.array(z.interpolate(min(z.length,k+1.5)).coords[0])-np.array(z.interpolate(max(0,k-1.5)).coords[0])
                if rahmen.contains(x) and np.hypot(*d)>.5:dazu(m,d/np.hypot(*d))
aus=[[*rund(m).tolist(),round(r,3),round(l,1),n] for m,r,l,n in bruecken]
print(len(aus),'Brücken, davon gross',[b[2:] for b in aus if b[4]])

# ---------- Gassen am Wasser: Stellen für Leute, Laternen ----------
T=STRtree([shapely.Polygon(h[0]) for h in haus]);leute=[]
for q in G:
    if q['subtype']!='road' or q['class'] not in('pedestrian','footway'):continue
    l=form(q)
    if l.geom_type!='LineString' or not rahmen.contains(l):continue
    for d in np.arange(4,l.length,16):
        p=np.array(l.interpolate(d).coords[0]);v=float(an(p[None])[0])
        if -9<v<-1.1 and not len(T.query(shapely.Point(p).buffer(.6),'intersects')) and not any(np.hypot(*(p-o))<9 for o in leute[-40:]):leute.append(p)
print(len(leute),'Plätze für Leute')

orte=[]
for n,lo,la in ORTE:
    p=ort(lo,la);k=min(range(len(B)),key=lambda i:np.hypot(*(B[i]-p).T).min()+(1e9 if len(B[i])<8 else 0));c=B[k][np.hypot(*(B[k]-p).T).argmin()];orte.append([n,round(float(c[0])),round(float(c[1]))]);print(n,'versetzt um',round(float(np.hypot(*(c-p)))),'m')
nr={k:i for i,k in enumerate(knoten)}
J=dict(raster=[BOX[0],BOX[1],nx,ny,RASTER],knoten=[['',round(a,1),round(b,1),0] for a,b in knoten],orte=orte,kanten=[dict(a=nr[w[0]],b=nr[w[-1]],art='k',t=[],p=np.c_[rund(c),0*rund(c[:,0])].ravel().tolist()) for w,c in zip(L,B)],seen=[],
 land=[[kette(t.exterior.coords[:-1])]+[kette(r.coords[:-1]) for r in t.interiors] for g in land for t in teile(g)],haus=[[round(h,1),k]+kette(c) for c,h,k in haus],bruecken=aus,leute=[v for p in leute for v in rund(p).tolist()],wahr={k:[*map(lambda v:round(float(v),1),p)] for k,p in WAHR.items()})
json.dump(J,open(os.path.join(s.ZIEL,'venedig.json'),'w'),ensure_ascii=False,separators=(',',':'))
D=np.diff(Q.astype(np.int16),axis=1,prepend=0).astype(np.int8);open(os.path.join(s.ZIEL,'venedig.bin'),'wb').write(gzip.compress(D.tobytes(),9,mtime=0))
print({k:len(json.dumps(v,separators=(',',':')))//1000 for k,v in J.items()},'kB, Raster',nx,ny,os.path.getsize(os.path.join(s.ZIEL,'venedig.bin'))//1000,'kB')
k=.42;b=Image.new('RGB',(int((BOX[2]-BOX[0])*k),int((BOX[3]-BOX[1])*k)),'#5ab');d=ImageDraw.Draw(b);f=lambda c:[((x-BOX[0])*k,(BOX[3]-y)*k) for x,y in c]
for g in land:
    for t in teile(g):d.polygon(f(t.exterior.coords),fill='#ddc');[d.polygon(f(r.coords),fill='#5ab') for r in t.interiors]
for c,h,q in haus:d.polygon(f(c),fill='#c63' if q else '#c96')
for c,v in zip(B,breit):
    for i in range(len(c)-1):d.line(f(c[i:i+2]),fill='#f00' if v[i]<2.6 else '#fd0' if v[i]<4 else '#fff',width=2)
for q in aus:x,y=f([(q[0]/10,q[1]/10)])[0];d.ellipse((x-2,y-2,x+2,y+2),fill='#909')
for n,x,y in orte:x,y=f([(x,y)])[0];d.text((x,y),n,fill='#000')
b.save(os.path.join(ORDNER,'karte.png'))
