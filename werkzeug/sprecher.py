# Spricht die Moderation für das Autoradio und legt sie als radio/*.mp3 mit radio/texte.json ab.
# Aufruf:  STIMMEN=/pfad python3 werkzeug/sprecher.py radio [kuh rock gelato nebel verkehr orte]
# Im Ordner STIMMEN liegen die entpackten Modelle tts_models--de--thorsten--vits (v0.7.0_models) und tts_models--de--css10--vits (v0.8.0_models) von github.com/coqui-ai/TTS/releases.
# In deren config.json müssen die Pfade zu speaker_ids.json und language_ids.json stimmen. Braucht coqui-tts, torch, numpy, scipy, soundfile, ffmpeg.
# Liegt in HOEREN das Whisper-Modell sherpa-onnx-whisper-small (github.com/k2-fsa/sherpa-onnx, asr-models, dazu das Paket sherpa-onnx), hört es jede Aufnahme ab und die verständlichste von mehreren bleibt.
# Texte stehen in Schweizer Rechtschreibung. Für die Aussprache macht aus() daraus Lautschrift in deutscher Schreibweise.
import mundart as MU
import sys,os,re,json,difflib,subprocess,numpy as np,soundfile as sf
from scipy import signal
from TTS.utils.synthesizer import Synthesizer
import torch;torch.backends.mkldnn.enabled=False # sonst wächst der Speicher mit jeder neuen Satzlänge
SR=22050
# Stimme, Tonhöhe, Tempo
SPRECHER={'kuh':('thorsten',1.24,1.0),'rock':('thorsten',.91,1.16),'gelato':('css10',1.09,1.1),'nebel':('thorsten',1.08,1.06),'verkehr':('thorsten',1.0,1.1)}
# Schlüssel vor dem Punkt sagt, wann etwas passt: an (Sender eingeschaltet), lied (Ansage, Name des Stücks), so (immer), regen, schnee, nacht, jagd (mit Fahndungsstern), ruhig (lange nichts angestellt)
MODERATION={
'kuh':MU.KUH,'rock':MU.ROCK, # in Mundart, siehe mundart.py
'gelato':{
 'an':['Ciao, ciao! Radio Gelato, drei Kugeln Musik, bitte!','Radio Gelato! Hier ist Gianna. Ich moderiere mit Schokolade und Streusel.'],
 'lied.gelato':['Jetzt die Disco-Kugel. Vanille mit Glitzer!','Tanzschuhe an! Dieses Lied hat mehr Knöpfe als ein Flugzeug.'],
 'lied.italien':['Mandoline, Akkordeon und Sonne im Tank: Jetzt wird geschunkelt!','Dieses Lied riecht nach Zitronen. Ehrlich, schnuppere mal am Lautsprecher!'],
 'so':['Verlosung! Zu gewinnen gibt es ein Glacé. Oder das, was davon noch übrig ist.','Mein Rat für den Stau: ein Eis. Mein Rat gegen den Stau: zwei Eis.','Ein Hörer fragt: Ist Pistazie ein Gemüse? Ich sage: Ja! Fünf Portionen am Tag!','Die Möwe vor dem Fenster hat mir schon wieder die Waffel geklaut.','Heute im Angebot: Sonnenbrillen für Hunde. Sie sehen damit einfach besser aus.','Parkplatz gefunden? Glückwunsch! Das passiert nur alle vier Jahre.','Meine Nonna fährt schneller als du. Und sie strickt dabei!','Wer hat an der Uhr gedreht? Ach so, das war der Ventilator.'],
 'regen':['Es regnet ins Eis. Neue Sorte: Wassereis!','Regen? Das ist nur der Himmel, der seine Badewanne auswringt.'],
 'schnee':['Es schneit! Gratis-Glacé für alle!'],
 'nacht':['Gute Nacht, ihr Nachtschwärmer! Der Mond ist heute Zitrone.'],
 'jagd':['Sirenen im Rücken? Ganz ruhig, das ist nur ein sehr lauter Fanclub!','Die Polizei möchte dich sprechen. Vielleicht wollen sie nur ein Eis?'],
 'ruhig':['Alle fahren so brav heute. Mir schmilzt vor Langeweile das Eis!']},
'nebel':{
 'an':['Törööö! Welle Nebelhorn, hier spricht Kapitän Knurr!','Alle Mann an die Trompeten! Du hörst Welle Nebelhorn.'],
 'lied.nebelska':['Jetzt hüpfen alle! Auch die Fische. Hier kommt der Nebel-Ska!','Unsere Bläser haben Muscheln in den Trompeten. Das hört man, und es ist gut so.'],
 'lied.oberalp':['Surfen auf dem Oberalp! Die Welle ist gefroren, aber die Laune ist gut.','Nun ein Lied für alle, die auf dem Bergsee surfen. Also für dich.'],
 'so':['Seemannsweisheit: Wer oben schwimmt, hat unten nichts verloren.','Mein Papagei macht ab morgen die Nachrichten. Er wiederholt sowieso immer alles.','Im Hafen wurde eine Socke gefunden. Grösse sechsundvierzig, mit Fisch.','Ich war noch nie auf dem Meer. Aber in der Badewanne, da bin ich der Schrecken!','Ein Wal hat sich beschwert: Das Echolot sei ihm zu privat.','Piraten aufgepasst! Der Schatz liegt genau dort, wo keiner sucht. Mehr weiss ich auch nicht.','Der Schiffskoch hat Suppe gekocht. Sie bewegt sich noch.','Links heisst Backbord, rechts heisst Steuerbord. Und hinten heisst Oje.'],
 'regen':['Wasser von unten, Wasser von oben. Endlich ist es gerecht!','Es regnet. Die Enten geben zehn von zehn Punkten.'],
 'schnee':['Schnee an Deck! Der Papagei trägt jetzt Mütze.'],
 'nacht':['Nachtwache! Wer den Leuchtturm sieht, winkt bitte zurück.'],
 'jagd':['Blaulicht achteraus! Volle Kraft voraus!','Die Polizei ist an dir dran. Hast du schon Untertauchen probiert?'],
 'ruhig':['Spiegelglatte See, kein Unfug in Sicht. Da stimmt doch etwas nicht.']}}
# Verkehrsmeldung: Auftakt, Ort, Tat, Schluss. Die Untat kommt aus dem Spiel
VERKEHR=MU.VERKEHR
A_={'Klausenpass 1948 m':'Auf dem Klausenpass','Sattelegg 1190 m':'Auf der Sattelegg','Ibergeregg 1406 m':'Auf der Ibergeregg','Pragelpass 1550 m':'Auf dem Pragelpass','Klöntal':'Im Klöntal','Schöllenen':'In der Schöllenen','Gotthardpass 2106 m':'Auf dem Gotthardpass','Tremola':'In der Tremola','Oberalppass 2044 m':'Auf dem Oberalppass','Furkapass 2429 m':'Auf dem Furkapass','Urnerboden':'Auf dem Urnerboden','Muotathal':'Im Muotathal','Valico di Chiunzi 656 m':'Auf dem Pass von Chiunzi','Capo Vaticano':'Beim Capo Vaticano',
 'Canal Grande':'Auf dem Canal Grande','Rialto':'Beim Rialto','San Marco':'Bei San Marco','Accademia':'Bei der Accademia','Salute':'Bei der Salute','Arsenale':'Beim Arsenale','Giudecca':'Vor der Giudecca','Lagune Süd':'Draussen in der Lagune','Tronchetto':'Beim Tronchetto','Castello':'In Castello','Cannaregio':'In Cannaregio','San Polo':'In San Polo','Dorsoduro':'In Dorsoduro','San Giorgio':'Vor San Giorgio','San Michele':'Vor San Michele'}
# Aussprache: Wort -> Lautschrift (IPA)
LAUT={'verbeult':'fɛɐbɔʏlt','Paletten':'palɛtən','Törööö':'tøːrøːøː','Nebelhorn':'neːbəlhɔrn','Knurr':'knʊr','Haarnadelrock':'haːɐnaːdəlrɔk','Murmeltiere':'mʊrməltiːrə','Grimsel-Kracher':'ɡrɪmzəl kraxɐ','Gotthard-Hammer':'ɡɔthart hamɐ','Gotthard':'ɡɔthart','Gotthardpass':'ɡɔthartpas','Teufelsbrücke':'tɔʏfəlsbrʏkə','Gitarre':'ɡitarə','Diese':'diːzə','Dieses':'diːzəs','Fast':'fast','düster':'dyːstɐ','Lagune':'laɡˈuːnə','angebellt':'ˈanɡəbˌɛlt','Scheibenwischer':'ʃˈaɪbənvˌɪʃɜ','Lichtshow':'lˈɪçtʃoː','Luftgitarre':'lˈʊftɡiːtˌarə','Vanille':'vanˈɪljə','Trompeten':'trɔmpˈeːtən','Kapitän':'kapitˈɛːn','Papagei':'papaɡˈaɪ','sowieso':'zoːviːzˈoː','Leiterchen':'lˈaɪtɜçən','Sirenen':'ziːrˈeːnən','Mineralwasser':'mineːrˈɑːlvasɜ','Nachtwache':'nˈaxtvˌaxə','achteraus':'axtɜrˈaʊs','Stossstange':'ʃtˈoːsʃtaŋə','Fussgängerstreifen':'fˈuːsɡɛŋɜʃtrˌaɪfən','Lotse':'lˈoːtsə','Strassensperre':'ʃtrˈɑːsənʃpˌɛrə','Putschauto':'pˈʊtʃˌaʊtoː','Käseetikette':'kˈɛːzəetikˌɛtə','Applaus':'aplˈaʊs','Fahrplan':'fˈɑːɾplɑːn','Oje':'oːjˈeː','Gratis-Glacé':'ɡrˈɑːtis ɡlˈaseː',
 'Grüezi':'ɡrˈyətsi','mitenand':'mˌɪtənˈand','Vreni':'frˈeːni','Bless':'blˈɛs','Glacé':'ɡlˈaseː','Znüni':'tsnˈyːni','Znacht':'tsnˈaxt','Ciao':'tʃˈaʊ','ciao':'tʃˈaʊ','Gelato':'dʒelˈaːto','Gianna':'dʒˈana','Kevin':'kˈɛvɪn','Ska':'skˈaː','Nebel-Ska':'nˈeːbəlskˌaː','Surfen':'zˈœɾfən','surfen':'zˈœɾfən','Milchshake':'mˈɪlçʃeɪk','Fanclub':'fˈɛnklʊp','Stubete':'ʃtˈʊbətə','Disco-Kugel':'dˈɪskokˌuːɡəl','Raclette':'raklˈɛt','Tremola':'trˈeːmola','F M':'ɛf ˈɛm','Pistazie':'pɪstˈaːtsjə',
 'Schwyz':'ʃvˈiːts','Sisikon':'zˈiːsikoːn','Goldau':'ɡˈɔldaʊ','Göschenen':'ɡˈœʃənən','Muotathal':'mˈuətataːl','Ibergeregg':'ˈiːbərɡərˌɛk','Sattelegg':'zˈatəlɛk','Airolo':'aɪrˈoːlo','Gletsch':'ɡlˈɛtʃ','Tschamut':'tʃamˈʊt','Sedrun':'zedrˈuːn','Realp':'reˈalp','Schöllenen':'ʃˈœlənən','Einsiedeln':'ˈaɪnziːdəln','Unteriberg':'ˈʊntərˌiːbɛrk','Oberiberg':'ˈoːbərˌiːbɛrk','Oberalppass':'ˈoːbərˌalppas','Oberalp':'ˈoːbərˌalp','Rapperswil':'rˈapərsviːl','Pfäffikon':'pfˈɛfikoːn','Schmerikon':'ʃmˈɛrikoːn','Näfels':'nˈɛːfəls','Biberbrugg':'bˈiːbərbrʊk','Schindellegi':'ʃˈɪndəlleːɡi','Willerzell':'vˈɪlərtsɛl','Attinghausen':'ˈatɪŋhaʊzən','Silenen':'zˈiːlənən','Gurtnellen':'ɡʊrtnˈɛlən','Intschi':'ˈɪntʃi','Rufi':'rˈuːfi','Maseltrangen':'mˈaːzəltraŋən','Klöntal':'klˈøːntaːl','Hospental':'hˈɔspəntaːl','Pragelpass':'prˈaːɡəlpas','Unterschächen':'ˈʊntərʃɛxən',
 'Capo Vaticano':'kˈaːpo vatikˈaːno','Tropea':'tropˈeːa','Zambrone':'dzambrˈoːne','Briatico':'briˈaːtiko','Vibo Marina':'vˈiːbo marˈiːna','Pizzo':'pˈɪtso','Lamezia Terme':'lamˈeːtsja tˈɛrme','Falerna Marina':'falˈɛrna marˈiːna','Campora San Giovanni':'kˈampora san dʒovˈani','Amantea':'amantˈeːa','Aiello Calabro':'ajˈɛlo kˈaːlabro','Malito':'malˈiːto','Domanico':'domˈaːniko','Cosenza':'kozˈɛntsa','Fiumefreddo Bruzio':'fjumefrˈɛdo brˈuːtsjo','San Lucido':'san lˈuːtʃido','Grimaldi':'ɡrimˈaldi','Sorrento':'sorˈɛnto',"Sant'Agata":'santˈaːɡata','Positano':'pozitˈaːno','Praiano':'prajˈaːno','Conca dei Marini':'kˈɔŋka deɪ marˈiːni','Amalfi':'amˈalfi','Ravello':'ravˈɛlo','Chiunzi':'kjˈuntsi','Minori':'minˈoːri','Maiori':'majˈoːri','Cetara':'tʃetˈaːra','Vietri sul Mare':'vjˈɛtri sul mˈaːre','Salerno':'salˈɛrno',
 'Canal Grande':'kanˈal ɡrˈande','Rialto':'riˈalto','San Marco':'san mˈarko','Accademia':'akadˈeːmja','Salute':'salˈuːte','Santa Lucia':'sˈanta lutʃˈiːa','Cannaregio':'kanarˈeːdʒo','Arsenale':'arsenˈaːle','Giudecca':'dʒudˈɛka','San Giorgio':'san dʒˈɔrdʒo','San Polo':'san pˈɔːlo','Dorsoduro':'dorsodˈuːro','Fondamente Nove':'fondamˈɛnte nˈɔːve','Castello':'kastˈɛlo',"Sant'Elena":'santˈɛlena','San Michele':'san mikˈɛːle','Tronchetto':'tronkˈɛto'}
SCHREIB={'Grüezi':'Grüetsi','Vreni':'Freni','Bless':'Bläß','Glacé':'Glasseh','Gratis-Glacé':'Gratis Glasseh','Ciao':'Tschau','ciao':'tschau','Gelato':'Dschelato','Gianna':'Dschanna','Raclette':'Raklett','Fanclub':'Fänklub','Disco-Kugel':'Diskokugel','Käseetikette':'Käse-Etikette','Klausen-Ländler':'Klausenländler'}
SS=[('trass','traß'),('gross','groß'),('Gross','Groß'),('Grösse','Größe'),('Gruss','Gruß'),('heiss','heiß'),('weiss','weiß'),('dreiss','dreiß'),('Fuss','Fuß'),('fuss','fuß'),('toss','toß'),('ausse','auße'),('chliess','chließ'),('Schoss','Schoß')]
RX=lambda T:re.compile(r'(?<!\w)('+'|'.join(re.escape(a) for a in sorted(T,key=len,reverse=True))+r')(?!\w)')
def deutsch(t):
    for a,b in SS:t=t.replace(a,b)
    return t
V={}
def stimme(st):
    if st not in V:
        d=os.environ.get('STIMMEN','stimmen')+f'/tts_models--de--{st}--vits/tts_models--de--{st}--vits/';m=[f for f in os.listdir(d) if f.startswith('model_file')][0];v=V[st]=Synthesizer(tts_checkpoint=d+m,tts_config_path=d+'config.json');k=v.tts_model.tokenizer
        v.ph=k.phonemizer;v.rein=k.text_cleaner;k.use_phonemes=False
        if st=='thorsten':k.text_cleaner=None
    return V[st]
def lautschrift(v,t): # Wörter aus LAUT fest vorgeben, den Rest rechnet gruut
    aus='';p=0;f=lambda x:v.ph.phonemize(v.rein(deutsch(x)),separator='') if re.search(r'\w',x) else x
    def stueck(x): # Satzzeichen und Abstände am Rand behalten, gruut verschluckt sonst das nächste Wort
        a,m,b=re.match(r'^([\s.,!?:]*)(.*?)([\s.,!?:]*)$',x,re.S).groups();return a+f(m).rstrip('.')+b
    for m in RX(LAUT).finditer(t):aus+=stueck(t[p:m.start()])+LAUT[m[1]].replace('r','ʁ').replace('ɜ','ɐ').replace('ɾ','ɐ').replace('ɑ','a').replace('ˈ','').replace('ˌ','');p=m.end()
    aus+=stueck(t[p:]) if t[p:].strip() else '';return aus.replace('\u032f','').replace('  ',' ').strip()
OHR=None
def hoere(x,sr):
    global OHR
    if OHR is None:
        import sherpa_onnx as so;D=os.environ['HOEREN']+'/small-';OHR=so.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',language='de',num_threads=2)
    s=OHR.create_stream();s.accept_waveform(sr,np.r_[np.zeros(sr//4),x,np.zeros(sr//4)].astype('f4'));OHR.decode_stream(s);return s.result.text.strip()
rein=lambda t:re.sub(r'[^a-zäöü ]','',t.lower().replace('ß','ss'))
def sprich(wer,text):
    st,hoch,tempo=SPRECHER[wer];v=stimme(st);sr=v.output_sample_rate;v.tts_model.length_scale=hoch/tempo;v.tts_model.inference_noise_scale=.6;v.tts_model.inference_noise_scale_dp=.6
    if wer in('kuh','rock','verkehr'): # Mundart nach Gehör, Ortsnamen wie bisher
        a,o=text if isinstance(text,tuple) else (text,'');t=MU.laut(a)+(' '+lautschrift(v,o) if o else '');text=(a+' '+o).strip()
    else:t=lautschrift(v,text) if st=='thorsten' else deutsch(RX(SCHREIB).sub(lambda m:SCHREIB[m[1]],text))
    best=None
    for n in range((2 if wer=='verkehr' and len(text)<30 else 3) if 'HOEREN' in os.environ else 1):
        x=np.array(v.tts(t,speaker_name='de' if st=='css10' else None,language_name='de' if st=='css10' else None,split_sentences=False),'f4');g=''
        if 'HOEREN' in os.environ:g=hoere(x,sr)
        w=difflib.SequenceMatcher(None,rein(g),rein(text)).ratio()
        if best is None or w>best[0]:best=(w,x,g)
        if w>.94 or n==1 and w>.88:break
    w,x,g=best
    if g:print(f'  {w:.2f} {wer}: {text}'+('' if w>.93 else f'  << {g}  [{t}]'),flush=True)
    x=signal.resample_poly(x,1000,round(1000*hoch));ab=np.abs(x)>.012*max(.2,np.abs(x).max());i=np.where(ab)[0];x=x[max(0,i[0]-300):i[-1]+1500]
    # Klang wie aus dem Studio: Tiefen und Rauschen weg, Mitten nach vorn, verdichtet
    x=signal.sosfilt(signal.butter(2,110,'highpass',fs=SR,output='sos'),x);b=signal.sosfilt(signal.butter(1,[1500,4200],'bandpass',fs=SR,output='sos'),x);x=x+.7*b
    h=np.sqrt(signal.lfilter([.004],[1,-.996],x**2))+1e-4;x=x*(np.maximum(h,.02)**-.45);x=x/np.sqrt((x[np.abs(x)>.05*np.abs(x).max()]**2).mean())*.19;return np.tanh(x*1.25)/1.25
def teile(n,a): # Verhältniswort in Mundart, Name wie auf der Karte
    w=re.match(r'(Uf em Pass vo|Uf em|Uf de|Bi de|Dusse i de|Vor de|I de|Bim|Bi|Vor|Im|Am|Uf|I) ',a);return (a[:w.end()-1],a[w.end():]) if n not in MU.ORT else a
def datei(ziel,name,wer,texte): # viele Sätze hintereinander in einer Datei, dazwischen Stille
    st=[];t=.2;aus_={};L=np.zeros(int(.2*SR));st.append(L)
    for k,text in texte:
        x=sprich(wer,text);text=' '.join(text) if isinstance(text,tuple) else text;aus_.setdefault(k,[]).append([round(t,3),round(len(x)/SR,3),text]);p=np.zeros(int(.25*SR));st+=[x,p];t+=(len(x)+len(p))/SR
    x=np.concatenate(st);w=f'{ziel}/{name}.wav';sf.write(w,x,SR);subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-c:a','libmp3lame','-b:a','48k','-ac','1',f'{ziel}/{name}.mp3'],check=True);os.remove(w);print(name,round(t),'s',os.path.getsize(f'{ziel}/{name}.mp3')//1024,'kB',flush=True);return aus_
if __name__=='__main__':
    ziel=sys.argv[1];os.makedirs(ziel,exist_ok=True);nur=sys.argv[2:];hier=os.path.dirname(os.path.abspath(__file__));p=ziel+'/texte.json';J={}
    for n,m in MODERATION.items():
        if not nur or n in nur:J[n]=datei(ziel,n,n,[(k,t) for k,l in m.items() for t in l])
    if not nur or 'verkehr' in nur:J['verkehr']=datei(ziel,'verkehr','verkehr',[(k,t) for k,l in VERKEHR.items() for t in l])
    for r,f in(('ch','strassen'),('it','italien'),('ve','venedig')):
        if not nur or 'orte' in nur:
            o=[x['n'] if isinstance(x,dict) else x[0] for x in json.load(open(os.environ.get('WELT',hier+'/../welt')+f'/{f}.json'))['orte']];J['orte-'+r]=datei(ziel,'orte-'+r,'verkehr',[(re.sub(r' \d+ m$','',n),teile(re.sub(r' \d+ m$','',n),MU.ort(re.sub(r' \d+ m$','',n),A_.get(n,'Bei '+n)))) for n in o])
    if os.path.exists(p):J={**json.load(open(p)),**J}
    json.dump(J,open(p,'w'),ensure_ascii=False,separators=(',',':'));print(os.path.getsize(p)//1024,'kB Text')
