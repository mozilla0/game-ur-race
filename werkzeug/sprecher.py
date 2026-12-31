# Spricht die Moderation für das Autoradio in vier Sprachen und legt sie als radio/<Sprache>/*.mp3 mit radio/<Sprache>/texte.json ab. Die Texte stehen in radiotexte.py.
# Aufruf:  STIMMEN=/pfad python3 werkzeug/sprecher.py radio de [kuh rock gelato nebel verkehr orte]     (höchstens zwei Sprachen gleichzeitig, sonst reicht der Speicher nicht)
# Im Ordner STIMMEN liegen entpackt, alle von GitHub:
#   github.com/coqui-ai/TTS/releases: tts_models--de--thorsten--vits (v0.7.0_models), tts_models--de--css10--vits und tts_models--fr--css10--vits (v0.8.0_models)
#   github.com/k2-fsa/sherpa-onnx/releases: kokoro-multi-lang-v1_0 (tts-models), sherpa-onnx-whisper-small (asr-models). Whisper hört jede Aufnahme ab, die verständlichste bleibt.
# In den config.json von css10 zeigt speakers_file auf speaker_ids.json und language_ids_file auf language_ids.json, das setzt stimme() selbst.
# Braucht coqui-tts[codec], torch, onnxruntime, sherpa-onnx, phonemizer-fork, espeakng-loader, numpy, scipy, soundfile, ffmpeg.
# Texte stehen in Schweizer Rechtschreibung. Für die Aussprache macht deutsch() daraus deutsche Schreibweise.
import sys,os,re,json,glob,difflib,subprocess,tempfile,numpy as np,soundfile as sf
from scipy import signal
from radiotexte import SPRACHEN,MODERATION,VERKEHR,ort
SR=22050;D=os.environ.get('STIMMEN','stimmen')
# Stimme, Tonhöhe, Tempo. Zahlen sind Stimmen von Kokoro: 35 Sara, 36 Nicola, 30 Siwis, 21 Emma, 22 Isabella, 24 Daniel, 25 Fable, 26 George
SPRECHER={
'de':{'kuh':('css10',.97,1.05),'rock':('thorsten',.91,1.16),'gelato':('css10',1.1,1.1),'nebel':('thorsten',1.08,1.02),'verkehr':('thorsten',1.0,1.1)},
'en':{'kuh':(21,1,1.05),'rock':(25,.97,1.1),'gelato':(22,1.05,1.05),'nebel':(26,1.04,1.0),'verkehr':(24,1,1.05)},
'fr':{'kuh':(30,.97,1.0),'rock':('gilles',.94,1.1),'gelato':(30,1.07,1.05),'nebel':('gilles',1.08,1.0),'verkehr':(30,.92,1.05)},
'it':{'kuh':(35,.97,1.0),'rock':(36,.96,1.1),'gelato':(35,1.07,1.05),'nebel':(36,1.08,1.0),'verkehr':(36,1.0,1.05)}}
# Aussprache: Wort -> Lautschrift (IPA)
LAUT={'Ahoi':'ahˈɔʏ','Joghurt':'jˈoːɡʊrt','Unsere':'ˈʊnzərə','wiederholt':'viːdɐhˈoːlt','überholt':'yːbɐhˈoːlt','dunkel':'dˈʊŋkəl','weg':'vˈɛk','verbeult':'fɛɐbɔʏlt','Paletten':'palɛtən','Törööö':'tøːrøːøː','Nebelhorn':'neːbəlhɔrn','Knurr':'knʊr','Haarnadelrock':'haːɐnaːdəlrɔk','Murmeltiere':'mʊrməltiːrə','Grimsel-Kracher':'ɡrɪmzəl kraxɐ','Gotthard-Hammer':'ɡɔthart hamɐ','Gotthard':'ɡɔthart','Gotthardpass':'ɡɔthartpas','Teufelsbrücke':'tɔʏfəlsbrʏkə','Gitarre':'ɡitarə','Diese':'diːzə','Dieses':'diːzəs','Fast':'fast','düster':'dyːstɐ','Lagune':'laɡˈuːnə','angebellt':'ˈanɡəbˌɛlt','Scheibenwischer':'ʃˈaɪbənvˌɪʃɜ','Lichtshow':'lˈɪçtʃoː','Luftgitarre':'lˈʊftɡiːtˌarə','Vanille':'vanˈɪljə','Trompeten':'trɔmpˈeːtən','Kapitän':'kapitˈɛːn','Papagei':'papaɡˈaɪ','sowieso':'zoːviːzˈoː','Leiterchen':'lˈaɪtɜçən','Sirenen':'ziːrˈeːnən','Mineralwasser':'mineːrˈɑːlvasɜ','Nachtwache':'nˈaxtvˌaxə','achteraus':'axtɜrˈaʊs','Stossstange':'ʃtˈoːsʃtaŋə','Fussgängerstreifen':'fˈuːsɡɛŋɜʃtrˌaɪfən','Lotse':'lˈoːtsə','Strassensperre':'ʃtrˈɑːsənʃpˌɛrə','Putschauto':'pˈʊtʃˌaʊtoː','Käseetikette':'kˈɛːzəetikˌɛtə','Applaus':'aplˈaʊs','Fahrplan':'fˈɑːɾplɑːn','Oje':'oːjˈeː','Gratis-Glacé':'ɡrˈɑːtis ɡlˈaseː',
 'Grüezi':'ɡrˈyətsi','mitenand':'mˌɪtənˈand','Vreni':'frˈeːni','Bless':'blˈɛs','Glacé':'ɡlˈaseː','Znüni':'tsnˈyːni','Znacht':'tsnˈaxt','Ciao':'tʃˈaʊ','ciao':'tʃˈaʊ','Gelato':'dʒelˈaːto','Gianna':'dʒˈana','Burbero':'bˈʊrbero','Röbi':'rˈøːbi','Venedig':'venˈeːdɪç','Kevin':'kˈɛvɪn','Ska':'skˈaː','Nebel-Ska':'nˈeːbəlskˌaː','Surfen':'zˈœɾfən','surfen':'zˈœɾfən','Milchshake':'mˈɪlçʃeɪk','Fanclub':'fˈɛnklʊp','Stubete':'ʃtˈʊbətə','Disco-Kugel':'dˈɪskokˌuːɡəl','Raclette':'raklˈɛt','Tremola':'trˈeːmola','F M':'ɛf ˈɛm','Pistazie':'pɪstˈaːtsjə',
 'Schwyz':'ʃvˈiːts','Sisikon':'zˈiːsikoːn','Goldau':'ɡˈɔldaʊ','Göschenen':'ɡˈœʃənən','Muotathal':'mˈuətataːl','Ibergeregg':'ˈiːbərɡərˌɛk','Sattelegg':'zˈatəlɛk','Airolo':'aɪrˈoːlo','Gletsch':'ɡlˈɛtʃ','Tschamut':'tʃamˈʊt','Sedrun':'zedrˈuːn','Realp':'reˈalp','Schöllenen':'ʃˈœlənən','Einsiedeln':'ˈaɪnziːdəln','Unteriberg':'ˈʊntərˌiːbɛrk','Oberiberg':'ˈoːbərˌiːbɛrk','Oberalppass':'ˈoːbərˌalppas','Oberalp':'ˈoːbərˌalp','Rapperswil':'rˈapərsviːl','Pfäffikon':'pfˈɛfikoːn','Schmerikon':'ʃmˈɛrikoːn','Näfels':'nˈɛːfəls','Biberbrugg':'bˈiːbərbrʊk','Schindellegi':'ʃˈɪndəlleːɡi','Willerzell':'vˈɪlərtsɛl','Attinghausen':'ˈatɪŋhaʊzən','Silenen':'zˈiːlənən','Gurtnellen':'ɡʊrtnˈɛlən','Intschi':'ˈɪntʃi','Rufi':'rˈuːfi','Maseltrangen':'mˈaːzəltraŋən','Klöntal':'klˈøːntaːl','Hospental':'hˈɔspəntaːl','Pragelpass':'prˈaːɡəlpas','Unterschächen':'ˈʊntərʃɛxən',
 'Capo Vaticano':'kˈaːpo vatikˈaːno','Tropea':'tropˈeːa','Zambrone':'dzambrˈoːne','Briatico':'briˈaːtiko','Vibo Marina':'vˈiːbo marˈiːna','Pizzo':'pˈɪtso','Lamezia Terme':'lamˈeːtsja tˈɛrme','Falerna Marina':'falˈɛrna marˈiːna','Campora San Giovanni':'kˈampora san dʒovˈani','Amantea':'amantˈeːa','Aiello Calabro':'ajˈɛlo kˈaːlabro','Malito':'malˈiːto','Domanico':'domˈaːniko','Cosenza':'kozˈɛntsa','Fiumefreddo Bruzio':'fjumefrˈɛdo brˈuːtsjo','San Lucido':'san lˈuːtʃido','Grimaldi':'ɡrimˈaldi','Sorrento':'sorˈɛnto',"Sant'Agata":'santˈaːɡata','Positano':'pozitˈaːno','Praiano':'prajˈaːno','Conca dei Marini':'kˈɔŋka deɪ marˈiːni','Amalfi':'amˈalfi','Ravello':'ravˈɛlo','Chiunzi':'kjˈuntsi','Minori':'minˈoːri','Maiori':'majˈoːri','Cetara':'tʃetˈaːra','Vietri sul Mare':'vjˈɛtri sul mˈaːre','Salerno':'salˈɛrno',
 'Canal Grande':'kanˈal ɡrˈande','Rialto':'riˈalto','San Marco':'san mˈarko','Accademia':'akadˈeːmja','Salute':'salˈuːte','Santa Lucia':'sˈanta lutʃˈiːa','Cannaregio':'kanarˈeːdʒo','Arsenale':'arsenˈaːle','Giudecca':'dʒudˈɛka','San Giorgio':'san dʒˈɔrdʒo','San Polo':'san pˈɔːlo','Dorsoduro':'dorsodˈuːro','Fondamente Nove':'fondamˈɛnte nˈɔːve','Castello':'kastˈɛlo',"Sant'Elena":'santˈɛlena','San Michele':'san mikˈɛːle','Tronchetto':'tronkˈɛto'}
SCHREIB={'Vreni':'Freni','Bless':'Bläß','Glacé':'Glasseh','Gratis-Glacé':'Gratis Glasseh','Ciao':'Tschau','ciao':'tschau','Gelato':'Dschelato','Gianna':'Dschanna','Raclette':'Raklett','Fanclub':'Fänklub','Disco-Kugel':'Diskokugel','Käseetikette':'Käse-Etikette','Klausen-Ländler':'Klausenländler'}
SS=[('trass','traß'),('gross','groß'),('Gross','Groß'),('Grösse','Größe'),('Gruss','Gruß'),('heiss','heiß'),('weiss','weiß'),('dreiss','dreiß'),('Fuss','Fuß'),('fuss','fuß'),('toss','toß'),('ausse','auße'),('chliess','chließ'),('Schoss','Schoß')]
RX=lambda T:re.compile(r'(?<!\w)('+'|'.join(re.escape(a) for a in sorted(T,key=len,reverse=True))+r')(?!\w)')
def deutsch(t):
    for a,b in SS:t=t.replace(a,b)
    return t
V={}
def stimme(st):
    if st not in V:
        import torch;torch.backends.mkldnn.enabled=False;torch.set_num_threads(2) # mkldnn: sonst wächst der Speicher mit jeder neuen Satzlänge
        from TTS.utils.synthesizer import Synthesizer
        n='tts_models--'+{'thorsten':'de--thorsten','css10':'de--css10','gilles':'fr--css10'}[st]+'--vits';d=glob.glob(f'{D}/**/{n}/model_file*',recursive=True);d=os.path.dirname([x for x in d if '__MACOSX' not in x][0])+'/'
        c=json.load(open(d+'config.json'))
        def setz(o):
            for k,v in o.items():
                if isinstance(v,dict):setz(v)
                elif k in('speakers_file','language_ids_file') and os.path.exists(d+'speaker_ids.json'):o[k]=d+('speaker' if k[0]=='s' else 'language')+'_ids.json'
        setz(c);p=tempfile.mktemp('.json');json.dump(c,open(p,'w'));v=V[st]=Synthesizer(tts_checkpoint=glob.glob(d+'model_file*')[0],tts_config_path=p);k=v.tts_model.tokenizer
        if st=='thorsten':k.phonemizer.phonemize=lambda x,*a,**b:x;k.text_cleaner=None # die Lautschrift kommt fertig aus lautschrift()
    return V[st]
def lautschrift(t): # Wörter aus LAUT fest vorgeben, den Rest rechnet espeak
    aus='';p=0
    def stueck(x):
        a,m,b=re.match(r'^([\s.,!?:]*)(.*?)([\s.,!?:]*)$',x,re.S).groups();return a+(ipa(deutsch(m),'de') if m else '')+b
    for m in RX(LAUT).finditer(t):aus+=stueck(t[p:m.start()])+LAUT[m[1]];p=m.end()
    return ers(aus+stueck(t[p:]),[('ɔø','ɔʏ'),('[rɾ]','ʁ'),('ɜ','ɐ'),('ɑ','a'),('[ˈˌ\u032f]','')])
# Kokoro bekommt Lautschrift aus espeak. Fremde Namen: deutsche oder italienische Lautschrift, angepasst an die Laute der Sprache
E={}
def ipa(t,l):
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    if not E:
        import espeakng_loader as e;EspeakWrapper.set_library(e.get_library_path());EspeakWrapper.set_data_path(e.get_data_path())
    if l not in E:
        from phonemizer.backend import EspeakBackend;E[l]=EspeakBackend({'en':'en-gb','fr':'fr-fr'}.get(l,l),preserve_punctuation=True,with_stress=True,language_switch='remove-flags')
    return re.sub('[\u0361\u0329\u032f\u200d-]','',E[l].phonemize([t],strip=True)[0])
ers=lambda t,l:__import__('functools').reduce(lambda x,q:re.sub(q[0],q[1],x),l,t)
KOK=[('tː?ʃ','ʧ'),('dː?ʒ','ʤ'),('tː?s','ʦ'),('dː?z','ʣ')]
ENG=[('eɪ','A'),('aɪ','I'),('aʊ','W'),('ɔɪ','Y'),('əʊ|oʊ','Q'),('ɐ','ə'),('ᵻ','ɪ'),('t(?=s)','t')]+KOK[:2]
FREMD={'en':[('pf','f'),('x|ç','k'),('yː|y|ʏ','uː'),('œ|øː|ø','ɜː'),('ɾ|ʁ|r','ɹ'),('a(?![ɪʊː])','a'),('oː','ɔː'),('eː','ɛ')],'fr':[('ç','ʃ'),('x','k'),('ʏ','y'),('ɪ','i'),('ʊ','u'),('ɾ|r|ɐ','ʁ'),('h',''),('ː','')],'it':[('ç|x','k'),('yː|y|ʏ','u'),('œ|øː|ø','e'),('ɾ|ʁ','r'),('ɜ|ɐ','er'),('ə','e'),('h',''),('ɪ','i'),('ʊ','u')]}
SUED={'Gianna','Burbero','Tropea'}|{n for n in LAUT if n[0].isupper() and any(n==x or n.startswith(x) for x in ('Capo','Trop','Zambr','Briat','Vibo','Pizz','Lamez','Faler','Campora','Amant','Aiell','Malit','Doman','Cosen','Fiume','San ','Grimaldi','Sorr','Sant','Posit','Praian','Conca','Amalf','Ravel','Chiun','Minor','Maior','Cetar','Vietri','Saler','Canal','Rialt','Accad','Salut','Cannar','Arsen','Giudec','Dorso','Fonda','Castel','Tronch'))}
CH_ORTE=set()
def kokoro_laut(t,l):
    namen={'Vreni':'freːni','Röbi':'røːbi','Klausen':'klˈaʊzən','Gotthard':'ɡˈɔthart','Grimsel':'ɡrˈɪmzəl','Bless':'blˈɛs','Ciao':'tʃˈao','ciao':'tʃˈao','Gelato':'dʒelˈaːto'}
    for n in CH_ORTE:
        if n not in namen:namen[n]=LAUT.get(n) or ipa(n,'de')
    for n in SUED:
        if l!='it':namen[n]=LAUT.get(n) or ipa(n,'it')
    if l=='fr':namen={**namen,'Gothard':'ɡɔtˈar','Oberalp':'ˈoːbərˌalp'};namen|={'l’'+n:'l'+q for n,q in namen.items()} # sonst liest espeak das l vor dem Namen als Buchstaben
    aus='';p=0
    def teil(x):
        a,m,b=re.match(r'^([\s.,!?:]*)(.*?)([\s.,!?:]*)$',x,re.S).groups();return a+(ipa(m,l) if m else '')+b
    for m in RX(namen).finditer(t):aus+=teil(t[p:m.start()])+ers(namen[m[1]],FREMD[l]);p=m.end()
    return ers(aus+teil(t[p:]),ENG if l=='en' else KOK)
# Die Stimme Gilles liest Buchstaben: fremde Namen so schreiben, wie man sie auf Französisch liest
def franz(t):
    D_=[('sch','ch'),('ä','è'),('ö','eu'),('ü','û'),('w','v'),('ei','aï'),('ck','k'),('tz','ts'),('z','ts'),('u(?!i)','ou'),('au','aou'),('en$','enne'),('g(?=[ei])','gu'),('^s','s')]
    I_=[('cch','k'),('ch','k'),('c(?=[ei])','tch'),('gi(?=[aou])','dj'),('g(?=[ei])','dj'),('gh','gu'),('zz','ts'),('z','dz'),('u','ou'),('e(?= |$)','é')]
    fest={'Röbi':'Reubi','Klausen':'Klaouzenne','Schwyz':'Chvits','Gotthard':'Gothard','Schöllenen':'Cheulenenne','Muotathal':'Mouotatal','Burbero':'Bourbéro','Andermatt':'Andermate','Rialto':'Rialto','San Marco':'San Marco','Accademia':'Accadémia','Salute':'Salouté','Venise':'Venise'}
    for n in sorted(CH_ORTE|SUED|set(fest),key=len,reverse=True):
        r=fest.get(n) or ers(n.lower(),D_ if n in CH_ORTE and n not in('Airolo','Tremola') else I_);t=re.sub(r'(?<!\w)'+re.escape(n)+r'(?!\w)',lambda m:r.capitalize(),t)
    return t.replace('’',"'").replace('Klöntal','Kleuntal')
def kokoro(ph,nr,tempo):
    if 'k' not in V:
        import onnxruntime as o;so=o.SessionOptions();so.intra_op_num_threads=2;tok={};d=glob.glob(D+'/**/kokoro-multi-lang-v1_0',recursive=True)[0]+'/'
        for z in open(d+'tokens.txt',encoding='utf8'):a,b=z.rstrip('\n').rsplit(' ',1);tok[a or ' ']=int(b)
        V['k']=o.InferenceSession(d+'model.onnx',so),tok,np.fromfile(d+'voices.bin','f4').reshape(-1,510,1,256)
    s,tok,st=V['k'];weg={c for c in ph if c not in tok}
    if weg:print('  unbekannte Laute',weg,ph)
    i=[tok[c] for c in ph if c in tok];return s.run(None,{'tokens':np.array([[0,*i,0]],'i8'),'style':st[nr][len(i)],'speed':np.array([tempo],'f4')})[0].ravel(),24000
OHR={}
def hoere(x,sr,l):
    if l not in OHR:
        import sherpa_onnx as so;d=[p for p in glob.glob(D+'/**/small-encoder.int8.onnx',recursive=True) if os.path.exists(p.replace('encoder','decoder'))][-1].replace('encoder.int8.onnx','');OHR[l]=so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language=l,num_threads=2)
    s=OHR[l].create_stream();s.accept_waveform(16000,signal.resample_poly(np.r_[np.zeros(sr//4),x,np.zeros(sr//4)],16000//50,sr//50).astype('f4'));OHR[l].decode_stream(s);return s.result.text.strip()
rein=lambda t:re.sub(r'\W|_','',t.lower().replace('ß','ss'))
def sprich(wer,text,l):
    st,hoch,tempo=SPRECHER[l][wer];best=None;name=len(text)<34
    for n in range(4):
        if isinstance(st,int):ph=kokoro_laut(text,l);x,sr=kokoro(ph,st,tempo/hoch*(1,.93,1.05,.88)[n])
        else:
            v=stimme(st);sr=v.output_sample_rate;v.tts_model.length_scale=hoch/tempo*(1,1,1.06,1.1)[n];v.tts_model.inference_noise_scale=.6;v.tts_model.inference_noise_scale_dp=.6
            ph=lautschrift(text) if st=='thorsten' else deutsch(RX(SCHREIB).sub(lambda m:SCHREIB[m[1]],text)) if st=='css10' else franz(text)
            x=np.array(v.tts(ph,speaker_name={'css10':'de','gilles':'gilles'}.get(st),language_name={'css10':'de','gilles':'fr'}.get(st),split_sentences=False),'f4')
        g=hoere(x,sr,l);w=difflib.SequenceMatcher(None,rein(g),rein(text),autojunk=False).ratio()
        if best is None or w>best[0]:best=(w,x,g)
        if w>(.68 if re.search(r'\d',g) else .9 if n<1 else .86) or n and (name or n>1):break # Whisper schreibt Zahlen als Ziffern
    w,x,g=best;print(f'  {w:.2f} {l} {wer}: {text}'+('' if w>.9 else f'  << {g}  [{ph}]'),flush=True)
    x=signal.resample_poly(x,SR//50,sr//50) if sr!=SR else x
    x=signal.resample_poly(x,1000,round(1000*hoch));ab=np.abs(x)>.012*max(.2,np.abs(x).max());i=np.where(ab)[0];x=x[max(0,i[0]-300):i[-1]+1500]
    # Klang wie aus dem Studio: Tiefen und Rauschen weg, Mitten nach vorn, verdichtet
    x=signal.sosfilt(signal.butter(2,110,'highpass',fs=SR,output='sos'),x);b=signal.sosfilt(signal.butter(1,[1500,4200],'bandpass',fs=SR,output='sos'),x);x=x+.7*b
    h=np.sqrt(signal.lfilter([.004],[1,-.996],x**2))+1e-4;x=x*(np.maximum(h,.02)**-.45);x=x/np.sqrt((x[np.abs(x)>.05*np.abs(x).max()]**2).mean())*.19;return np.tanh(x*1.25)/1.25
def datei(ziel,name,wer,texte,l): # viele Sätze hintereinander in einer Datei, dazwischen Stille
    st=[np.zeros(int(.2*SR))];t=.2;aus={}
    for k,text in texte:
        x=sprich(wer,text,l);aus.setdefault(k,[]).append([round(t,3),round(len(x)/SR,3),text]);p=np.zeros(int(.25*SR));st+=[x,p];t+=(len(x)+len(p))/SR
    w=f'{ziel}/{name}.wav';sf.write(w,np.concatenate(st),SR);subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-map_metadata','-1','-c:a','libmp3lame','-b:a','40k','-ac','1',f'{ziel}/{name}.mp3'],check=True);os.remove(w);print(name,round(t),'s',os.path.getsize(f'{ziel}/{name}.mp3')//1024,'kB',flush=True);return aus
if __name__=='__main__':
    l=sys.argv[2];i=SPRACHEN.index(l);ziel=f'{sys.argv[1]}/{l}';os.makedirs(ziel,exist_ok=True);nur=sys.argv[3:];hier=os.path.dirname(os.path.abspath(__file__));O={}
    for r,f in(('ch','strassen'),('it','italien'),('ve','venedig')):O[r]=[re.sub(r' \d+ m$','',x['n'] if isinstance(x,dict) else x[0]) for x in json.load(open(os.environ.get('WELT',hier+'/../welt')+f'/{f}.json'))['orte']]
    CH_ORTE.update(O['ch'])
    def auf(n,*a): # jede Datei gleich eintragen, damit ein Abbruch nichts verliert
        x=datei(ziel,n,*a,l);p=ziel+'/texte.json';J=json.load(open(p)) if os.path.exists(p) else {};J[n]=x;json.dump(J,open(p,'w'),ensure_ascii=False,separators=(',',':'))
    for n,m in MODERATION.items():
        if not nur or n in nur:auf(n,n,[(k,t[i]) for k,q in m.items() for t in q])
    if not nur or 'verkehr' in nur:auf('verkehr','verkehr',[(k,t[i]) for k,q in VERKEHR.items() for t in q])
    for r in O:
        if not nur or 'orte' in nur:auf('orte-'+r,'verkehr',[(n,ort(n)[i]) for n in O[r]])
