import json,os,sys,numpy as np
from matplotlib.colors import LightSource
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
J=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../../welt/strassen.json'))
def lade(n):
    j=json.load(open(n+'.json'));A=np.array(j['d'],float).reshape(j['nz'],j['nx'],5);return j,A
def male(ax,n):
    j,A=lade(n);s=j['s'];e=[j['x0'],j['x0']+j['nx']*s,j['z0'],j['z0']+j['nz']*s];h=A[...,0]
    ax.imshow(LightSource(315,45).shade(h,cmap=p.cm.terrain,vert_exag=1,dx=s,dy=s),extent=e,origin='lower')
    X=np.arange(j['nx'])*s+j['x0'];Z=np.arange(j['nz'])*s+j['z0'];ax.contour(X,Z,h,levels=np.arange(0,700,20),colors='k',linewidths=.3)
    w=np.where(A[...,4]>-900,1.,np.nan);ax.imshow(w,extent=e,origin='lower',cmap='Blues',vmin=0,vmax=1.3)
    v=np.where(A[...,3]==2,1.,np.nan);ax.imshow(v,extent=e,origin='lower',cmap='Reds',vmin=0,vmax=2,alpha=.5)
    for k in J['kanten']:
        q=np.array(k['p']).reshape(-1,3)/10;ax.plot(-q[:,0],q[:,1],color='orange' if k['art']=='a' else 'k',lw=1.6 if k['art']=='a' else 1)
    for o in J['orte']:
        if e[0]<-o[1]<e[1] and e[2]<o[2]<e[3]:ax.text(-o[1],o[2],o[0],fontsize=8,color='m')
    ax.set_xlim(e[1],e[0]);ax.set_ylim(e[2],e[3]);ax.set_aspect('equal')
if __name__=='__main__':
    f,a=p.subplots(1,4,figsize=(26,16),gridspec_kw=dict(width_ratios=[1,1,1,1]))
    for q,n in zip(a,['reuss','egg','sattel','andermatt']):male(q,n)
    p.tight_layout();p.savefig('karte.png',dpi=70)
