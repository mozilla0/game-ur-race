"""Berechnet die Klänge für Italien: Zweizylinder der Nocciolina, Anlasser, Hupe, Zikaden und Meeresrauschen.

Aufruf: python3 werkzeug/nocciolina.py sounds    (braucht numpy, scipy, soundfile und ffmpeg)
Alle Klänge sind gerechnet, es stecken keine fremden Aufnahmen darin. Die Schlaufen sind kreisförmig gefaltet und darum nahtlos.
"""
import sys,os,subprocess,numpy as np,soundfile as sf
from scipy import signal
SR=44100;Z=sys.argv[1];rng=np.random.default_rng(57);VOR=.12
def schreibe(n,x,schlaufe=True,laut=.13):
    x=x-x.mean();x=x*laut/np.sqrt((x**2).mean());x=np.tanh(x*1.1)/1.1;v=int(VOR*SR);y=np.r_[x[-v:],x,x[:v]] if schlaufe else x;p=f'{Z}/{n}'
    sf.write(p+'.wav',y,SR);subprocess.run(['ffmpeg','-v','error','-y','-i',p+'.wav','-c:a','libmp3lame','-b:a','64k',p+'.mp3'],check=True);os.remove(p+'.wav');print(n,len(x)/SR)
def kreis(x,h):n=len(x);H=np.zeros(n);m=min(n,len(h));H[:m]=h[:m];return np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(H),n) # Faltung im Kreis
def band(x,a,b):n=len(x);f=np.fft.rfftfreq(n,1/SR);X=np.fft.rfft(x);return np.fft.irfft(X/(1+(a/np.maximum(f,1))**6)/(1+(f/b)**6),n)
def rohr(*q,sek=.12):t=np.arange(int(sek*SR))/SR;return sum(g*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d,g in q)
def motor(f,sek=2.2):
    """f Zündungen pro Sekunde. Beide Kolben laufen gleich auf und ab (360 Grad), einer zündet etwas kräftiger: das ergibt das Knattern."""
    k=2*round(sek*f/2);n=int(round(k*SR/f));x=np.zeros(n);tick=np.zeros(n);geb=np.zeros(n);t=np.arange(n)/SR
    for i in range(k):
        s=(i+rng.normal(0,.012)+(.03 if i%2 else 0))*SR/f;a=(1 if i%2 else .74)*(1+rng.normal(0,.09));b=int(.0026*SR)
        for j in range(b*4):x[int(s+j)%n]+=a*(j/b)*np.exp(1-j/b)*(1+.5*rng.standard_normal()*np.exp(-j/b))
        for o,g in((.18,.8),(.62,1)): # Ventile und Stössel, zwei Ticks pro Umdrehung
            for j in range(90):tick[int(s+o*SR/f+j)%n]+=g*rng.standard_normal()*np.exp(-j/16)*(1+rng.normal(0,.2))
    u=np.arange(n)/n;y=kreis(x-x.mean(),rohr((92,.016,.5),(178,.013,.6),(355,.010,1),(690,.007,1.1),(1250,.0045,1),(2300,.0025,.8)))
    Y=np.fft.rfft(y);q=np.fft.rfftfreq(n,1/SR);y=np.fft.irfft(Y*(np.clip(q,40,2600)/300)**1.15,n);y=np.tanh(y/np.abs(y).max()*2.2);tick=band(tick,1800,6500);tick/=np.abs(tick).max();luft=band(rng.standard_normal(n),350,1700);luft/=luft.std()
    puls=.55+.45*np.sin(2*np.pi*k*u);sing=np.sin(2*np.pi*round(k*9)*u)*.5+np.sin(2*np.pi*round(k*4.5)*u)*.5 # Gebläse der Luftkühlung
    dreh=(f-14)/62;return band(y+.16*tick*(1.25-.5*dreh)+.035*luft*puls*(.6+1.6*dreh)+.045*sing*dreh,45,9000)
for i,f in enumerate((14,28,48,76)):schreibe(f'noccio-{i+1}',motor(f))
# Anlasser mit Seilzug: Ritzel rückt ein, Motor wird gedreht, springt an
n=int(1.7*SR);t=np.arange(n)/SR;an=np.zeros(n);w=2*np.pi*np.cumsum(330+70*np.sin(2*np.pi*7.5*t))/SR
an+=(np.sign(np.sin(w))*.25+np.sin(w*2.02)*.3+rng.standard_normal(n)*.25)*(.55+.45*np.sin(2*np.pi*7.5*t))*np.clip(t/.03,0,1)*np.clip((1.0-t)/.05,0,1);an=band(an,250,3500)*.6;an[:int(.03*SR)]+=band(rng.standard_normal(n),900,5000)[:int(.03*SR)]*1.2
m=motor(24,1.2)[:int(.8*SR)];m=m/np.abs(m).max()*np.minimum(1,np.arange(len(m))/SR/.05)*np.clip((.8-np.arange(len(m))/SR)/.3,0,1);an[int(.9*SR):int(.9*SR)+len(m)]+=m*1.1;schreibe('noccio-start',an,False,.12)
# Hupe: eine einzige, etwas heisere Membran
n=int(.42*SR);t=np.arange(n)/SR;h=sum(np.sin(2*np.pi*415*k*t+k)*g for k,g in((1,.7),(2,.9),(3,1),(4,.7),(5,.75),(6,.4),(7,.45),(8,.25),(9,.2),(11,.12)));h=np.tanh(h*.7)*(1+.12*np.sin(2*np.pi*83*t));e=np.clip(t/.012,0,1)*np.clip((.42-t)/.05,0,1);schreibe('noccio-hupe',np.r_[h*e,np.zeros(int(.05*SR))],False,.2)
# Zikaden: mehrere Tiere, jedes schnarrt in eigenen Schüben
n=int(5*SR);u=np.arange(n)/n;z=np.zeros(n)
for i in range(9):
    f0=rng.uniform(3900,5600);x=band(rng.standard_normal(n),f0*.93,f0*1.07);r=round(rng.uniform(26,44)*5);s=np.clip(np.sin(2*np.pi*(round(rng.uniform(2,6))*u+rng.random()))*1.4+.75,0,1);z+=x/x.std()*np.clip(np.sin(2*np.pi*(r*u+rng.random())),0,1)**.6*s*rng.uniform(.3,1)
schreibe('zikaden',z,True,.1)
# Brandung: drei Wellen, die auflaufen und zurückrauschen
n=int(9*SR);u=np.arange(n)/n;x=band(rng.standard_normal(n),60,700);h=band(rng.standard_normal(n),700,4200);x/=x.std();h/=h.std();y=x*.35
for p,g in((.05,1),(.37,.7),(.70,.9)):d=(u-p)%1;e=np.where(d<.07,(d/.07)**1.6,np.exp(-(d-.07)*11));e2=np.where(d<.09,(d/.09)**2.5,np.exp(-(d-.09)*8));y+=g*(x*e*.9+h*e2*.7)
schreibe('meer',y,True,.1)
