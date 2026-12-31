# Plant Bahnlinie, Seilbahnen und Schlittelwege auf dem abgetasteten Boden, schreibt bahn.json
import json,math,heapq,numpy as np,sys
from scipy.ndimage import map_coordinates,gaussian_filter1d
from bild import lade,J
class Feld:
    def __init__(s,n):
        s.j,s.A=lade(n)
    def __call__(s,k,x,z,o=1):
        x,z=np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(z,float));return map_coordinates(s.A[...,k],[(z-s.j['z0'])/s.j['s'],(x-s.j['x0'])/s.j['s']],order=o,mode='nearest')
STR=np.concatenate([np.column_stack([-q[:,0],q[:,1],q[:,2],np.full(len(q),{'a':5,'h':4.7,'p':4.3,'d':3.7,'k':4}[k['art']]),np.full(len(q),1 if k['art']=='a' else 0)]) for k in J['kanten'] for q in [(lambda p:np.concatenate([p[i]+(p[i+1]-p[i])*np.linspace(0,1,8,endpoint=False)[:,None] for i in range(len(p)-1)]+[p[-1:]]))(np.array(k['p'],float).reshape(-1,3)/10)]])
def strasse(x,z): # nächster Strassenpunkt: Abstand, Höhe, halbe Breite, Autobahn
    d=np.hypot(STR[:,0]-x,STR[:,1]-z);i=d.argmin();return d[i],STR[i,2],STR[i,3],STR[i,4]
def gleich(P,s,zu=False): # gleichmässige Punkte im Abstand s
    P=np.asarray(P,float)
    if zu:P=np.vstack([P,P[:1]])
    l=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];n=max(2,round(l[-1]/s));t=np.linspace(0,l[-1],n+1)
    if zu:t=t[:-1]
    return np.column_stack([np.interp(t,l,P[:,k]) for k in range(P.shape[1])])
def radius(P,zu=False):
    a,b,c=(np.roll(P,3,0),P,np.roll(P,-3,0));f=np.abs((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0]);r=np.hypot(*(b-a).T)*np.hypot(*(c-b).T)*np.hypot(*(c-a).T)/(2*f+1e-9);return r if zu else r[4:-4]
# ---------- Bahn ----------
def bahn():
    F=Feld('reuss');W=json.load(open('wege.json'));C=np.array(W['mitte'],float);ab=2.8
    from scipy.interpolate import CubicSpline
    t=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];C=CubicSpline(t,C)(np.linspace(0,t[-1],int(t[-1]/3)))
    T=np.gradient(C,axis=0);T/=np.hypot(*T.T)[:,None];Nn=np.column_stack([T[:,1],-T[:,0]])
    hin=C+Nn*ab;her=(C-Nn*ab)[::-1]
    def schleife(t,z,R): # Wendeschleife um z, angefahren in Richtung t, zuerst auf die eigene Seite
        N_=np.array([t[1],-t[0]]);return np.array([z+R*(-math.cos(w)*t+math.sin(w)*N_) for w in np.radians(np.linspace(58,302,60))])
    S1=schleife(T[-1],np.array(W['sued'][:2]),W['sued'][2]);N1=schleife(-T[0],np.array(W['nord'][:2]),W['nord'][2])
    P=gleich(np.vstack([hin,S1,her,N1]),2,True)
    for _ in range(2):P=np.column_stack([gaussian_filter1d(P[:,k],7,mode='wrap') for k in(0,1)]);P=gleich(P,2,True)
    n=len(P);g=F(0,P[:,0],P[:,1]);st=[strasse(*p) for p in P];d=np.array([s[0]-s[2]-(6 if s[3] else 0) for s in st]);frei=np.full(n,-99.)
    for i in range(n):
        q=np.hypot(STR[:,0]-P[i,0],STR[:,1]-P[i,1])<STR[:,3]+np.where(STR[:,4]>0,8.5,0)+4.5
        if q.any():frei[i]=STR[q,2].max()+6.7
    base=gaussian_filter1d(g+.45,14,mode='wrap');y=base.copy();gr=W['steil']
    ds=2.
    for i in np.where(frei>-90)[0]:
        k=np.abs((np.arange(n)-i+n//2)%n-n//2)*ds;y=np.maximum(y,frei[i]-gr*k)
    for f in range(400): # Steigung überall begrenzen, nur nach oben
        y=np.maximum(y,np.maximum(np.roll(y,1),np.roll(y,-1))-gr*ds)
    y=gaussian_filter1d(y,6,mode='wrap')
    print('Bahn',n*ds,'m, Radius min',radius(P,True).min().round(1),'Steigung',(np.abs(np.roll(y,-1)-y)/ds).max().round(3),'über Boden max',(y-g).max().round(1),'min',(y-g).min().round(1),'Strasse frei min',(y-frei)[frei>-90].min().round(2),'Wasser',int((F(4,P[:,0],P[:,1],0)>-900).sum()))
    HF=[]
    for nm,x,z in W['halte']:
        for i in [i for i in range(n) if np.hypot(*(P[i]-(x,z)))==min(np.hypot(P[(i+k)%n,0]-x,P[(i+k)%n,1]-z) for k in range(-60,61)) and np.hypot(*(P[i]-(x,z)))<30]:HF.append((nm,i,round(float(y[i]-g[i]),2),round(float(d[i]),1)))
    print(HF);return P,y,g,HF
# ---------- Schlittelweg ----------
def weg(F,oben,unten,steil=.16,frei=17,B=(.03,.6),W_=7):
    s=8;j=F.j;X,Z=j['nx'],j['nz'];h=F.A[...,0];dd=F.A[...,1];w=F.A[...,4];R=sorted({(a,b) for a in range(-3,4) for b in range(-3,4) if math.gcd(a,b)==1},key=lambda q:math.atan2(q[1],q[0]));K=len(R)
    c=lambda p:(round((p[0]-j['x0'])/s),round((p[1]-j['z0'])/s));a=c(oben);z=c(unten);Q=[(0,a[0],a[1],r) for r in range(K)];D={q[1:]:0 for q in Q};V={}
    while Q:
        k,x,y,r=heapq.heappop(Q)
        if D[(x,y,r)]<k:continue
        if abs(x-z[0])+abs(y-z[1])<2:break
        for dr in(-2,-1,0,1,2):
            q=(r+dr)%K;u,v=x+R[q][0],y+R[q][1]
            if not(2<u<X-3 and 2<v<Z-3) or w[v,u]>-900 or dd[v,u]<frei:continue
            l=math.hypot(*R[q])*s;f=(h[y,x]-h[v,u])/l;nah=min(math.hypot(u-a[0],v-a[1]),math.hypot(u-z[0],v-z[1]))*s<45
            if not nah and not B[0]<=f<=B[1]:continue
            k2=k+l*(1+W_*max(0,abs(f-steil)-.04))+abs(dr)*1.6
            if k2<D.get((u,v,q),1e9):D[(u,v,q)]=k2;V[(u,v,q)]=(x,y,r);heapq.heappush(Q,(k2,u,v,q))
    else:return None
    P=[];e=(x,y,r)
    while e in V:P.append((j['x0']+e[0]*s,j['z0']+e[1]*s));e=V[e]
    P=np.array([oben]+P[::-1]+[unten],float);P=gleich(P,2)
    e0,e1=P[0].copy(),P[-1].copy();G=np.column_stack([gaussian_filter1d(P[:,k],4.5,mode='nearest') for k in(0,1)]);G[0],G[-1]=e0,e1;P=gleich(G,2)
    y=gaussian_filter1d(F(0,P[:,0],P[:,1]),9,mode='nearest');y=np.minimum.accumulate(y-np.arange(len(y))*.02)+np.arange(len(y))*.0
    A=np.array([[np.hypot(*(P[i]-P[k])) for k in range(0,len(P),4) if abs(i-k)>30] and min(np.hypot(*(P[i]-P[k])) for k in range(0,len(P),4) if abs(i-k)>30) for i in range(0,len(P),4)])
    g=F(0,P[:,0],P[:,1]);print('  Weg',len(P)*2,'m, Fall',round(y[0]-y[-1]),'Radius min',radius(P).min().round(1),'Gefälle max',(-np.diff(y)/2).max().round(2),'Nachbar min',A.min().round(1),'Schnitt/Damm',(y-g).min().round(1),(y-g).max().round(1));return P,y
if __name__=='__main__':
    W=json.load(open('wege.json'));aus={}
    P,y,g,HF=bahn()
    import matplotlib.pyplot as p;from bild import male
    f,a=p.subplots(1,4,figsize=(30,16),gridspec_kw=dict(width_ratios=[.8,1,1,1]));male(a[0],'reuss');a[0].plot(P[:,0],P[:,1],'r',lw=1.2);v=y-g>3;a[0].plot(P[v,0],P[v,1],'c.',ms=3);a[0].set_ylim(-1350,420)
    for nm,i,*_ in HF:a[0].plot(*P[i],'y^')
    aus['bahn']=dict(p=[round(float(v),2) for q in zip(P[:,0],y,P[:,1]) for v in q],halte=[[n,int(i)] for n,i,*_ in HF]);aus['seil']=[]
    for ax,b in zip(a[1:],W['seil']):
        F=Feld(b['feld']);u,o=b['unten'],b['oben'];print(b['n'],'unten',F(0,*u).round(1),'Strasse',F(1,*u).round(1),'oben',F(0,*o).round(1),'Länge',round(math.dist(u,o)))
        male(ax,b['feld']);ax.plot(*zip(u,o),'m')
        r=weg(F,b['los'],b['ziel'],b.get('steil',.16),b.get('frei',17),b.get('B',(.03,.6)),b.get('w',7))
        if r:ax.plot(r[0][:,0],r[0][:,1],'r',lw=1.5)
        else:print('  kein Weg')
        aus['seil'].append(dict(n=b['n'],berg=b['berg'],unten=u,oben=o,dreh=b.get('dreh',0),weg=[round(float(v),2) for q in zip(r[0][:,0],r[1],r[0][:,1]) for v in q] if r else []))
        if 'schnitt' in b: # Weg vor den Stationen kürzen, damit er nicht durch sie hindurchführt. Die Höhe der Stationen bleibt
            s=aus['seil'][-1];v=s['weg'];i,j=b['schnitt'];s.update(yo=v[1],yu=v[-2],weg=v[i*3:j*3])
    p.tight_layout();p.savefig('plan.png',dpi=60);json.dump(aus,open('bahn.json','w'),separators=(',',':'),ensure_ascii=False)
