# Mundart nach Gehör geschrieben (Dieth-nah) -> Lautschrift. Kein stimmhaftes s, ch immer hinten, st und sp als scht und schp, ie/ue/üe als Zwielaut
import re
R=[('tsch','tʃ'),('sch','ʃ'),('ch','x'),('ck','kx'),('tz','ts'),('pf','pf'),('ph','f'),('qu','kv'),('ng','ŋ'),('nk','ŋk'),('schp','ʃp'),('st','ʃt'),('sp','ʃp'),
('üe','yə'),('ue','uə'),('ie','iə'),('öi','øɪ'),('äi','ɛɪ'),('ei','ɛɪ'),('ai','aɪ'),('äu','ɔɪ'),('eu','ɔɪ'),('ou','ɔʊ'),('au','aʊ'),
('aa','aː'),('ää','ɛː'),('ee','eː'),('ii','iː'),('oo','oː'),('öö','øː'),('uu','uː'),('üü','yː'),('ä','ɛ'),('ö','œ'),('ü','ʏ'),('a','a'),('o','ɔ'),('u','ʊ'),('z','ts'),('w','v'),('v','f'),('x','ks'),('y','i'),('r','ʁ'),('g','ɡ'),('c','k')]
R.sort(key=lambda q:-len(q[0]));D=dict(R);X=re.compile('|'.join(a for a,_ in R)+'|.')
VOK='aeiouäöüy'
# Wörter, die nicht nach der Regel gehen
AUSN=dict(q.split('=') for q in '''radio=ʁaːdio vreni=fʁeːni f=ɛf m=ɛm musig=muːsɪɡ raclette=ʁaklɛt röbi=ʁøːbi bless=blɛs bescht=bɛʃt chäsetikette=xɛːsetɪkɛtə kevin=kɛvɪn meer=meːʁ milchshake=mɪlkʃeɪk
minute=minuːtə name=namə sirene=siʁeːnə studio=ʃtuːdio lawine=laviːnə verchersmäldig=fɛʁxeːʁsmɛldɪɡ vercherszentrale=fɛʁxeːʁstsɛntʁaːlə verchersmäldig=fɛʁxeːʁsmɛldɪɡ liechtshow=liəxtʃoː losst=lɔst
gitarre=ɡitaʁə luftgitarre=lʊftɡitaʁə kanal=kanaːl polizei=pɔlitsɛɪ passiert=pasiəʁt fuessgängersträife=fuəsɡɛŋəʁʃtʁɛɪfə gchlöpft=kxlœpft passrock=pasʁɔk rocke=ʁɔkə rocker=ʁɔkəʁ haarnadlerock=haːʁnadləʁɔk hockt=hɔkt klickt=klɪkt
chnäckebrot=xnɛkəbʁoːt lack=lak stäcke=ʃtɛkə stuck=ʃtʊk tuggen=tʊɡə flöckli=flœkli zuetecke=tsuətɛkə vogel=foɡəl gotthard=ɡɔthaʁt ländler=lɛndləʁ stubete=ʃtuːbətə kart=kaʁt vatter=fatəʁ mami=mami applaus=aplaʊs traktor=tʁaktɔʁ
wäge=vɛːɡə überseh=ʏbəʁɡseː gseh=ɡseː vorsichtig=foːʁsɪxtɪɡ vorher=foːʁheːʁ sehr=seːʁ jagd=jaɡd rasends=ʁaːsənds letschthi=lɛtʃti jogurt=joɡʊʁt schöllene=ʃœlənə klöntal=klœntaːl muotathal=muətataːl tremola=tʁeːmola sattelegg=satəlɛk ibergeregg=iːbəʁɡəʁɛk pragelpass=pʁaːɡəlpas oberalppass=oːbəʁalppas furkapass=fʊʁkapas urnerbode=ʊʁnəʁboːdə'''.split())
def wort(w,LAUT=AUSN):
    if w in LAUT or w.lower() in LAUT:return LAUT.get(w) or LAUT[w.lower()]
    w=re.sub(r'([aeiouäöü])h(?=[^aeiouäöü]|$)',r'\1',w.lower().replace("'",''));w=re.sub(r'([bdfglmnprst])\1',r'\1',w);out='';voll=False;i=0
    for m in X.finditer(w):
        s=m[0];ende=m.end()==len(w)
        if s=='e':out+='ɛ' if not voll and not ende and not re.match(r'^(ver|vor|be)[^r]',w[m.start()-1 if m.start() else 0:]) else 'ə'
        elif s=='i':out+='i' if ende else 'ɪ'
        else:out+=D.get(s,s)
        if s[0] in VOK:voll=True
    return out
def laut(t,LAUT=AUSN):return re.sub(r"[A-Za-zÄÖÜäöüéè']+",lambda m:wort(m[0],LAUT),t)
# Schweizer Moderation in Mundart, gleiche Schlüssel und gleiche Reihenfolge wie MODERATION und VERKEHR in sprecher.py
KUH={
 'an':['Grüezi mitenand bi Radio Chueglogge! Da isch s Vreni, und d Chüe losed mit.','Radio Chueglogge, de Sänder mit em meischte Höi im Studio!'],
 'lied.stubete':['Jetz wird gschunklet! Da chunnt d Stubete im Stall. D Händ bitte trotzdem as Stüürrad!','S nächschte Stuck hät min Grossvatter gschribe. Uf de Rüggsiite vonere Chäsetikette.'],
 'lied.klausen':['Und jetz öppis Schnälls vom Chlausepass. Wer mitchlatscht, faart bitte rächts use.','Häbed eu fescht, jetz chunnt de Chlause-Ländler! D Chüe tanzed scho.'],
 'so':['D Hörerfraag vom Taag: Werum hät d Chue e Glogge? Wil iri Hörner nöd hupe chönd.','Öise Wätterfrosch hät kündt. Er säit, s Läiterli seg em z stotzig.','En Gruess gaat a de Bless, de Hofhund. Er hät hüt scho drü Poschtauto aabbället und käis verwütscht.','S Rezäpt vo de Wuche: Raclette. Zuetate: Chääs. Und no mee Chääs.','Gsuecht wird e Chue, wo Flöckli häisst. Si losst uf ire Name, aber nume, wänn si wott.','Min Traktor faart driissg. Mit Ruggewind sogar äinedriissg!','Vorane hät es Murmeltier aaglüüte. Es hät nume pfiffe und wider uufghänkt.','De Chääs im Studio isch jetz zwäi Jaar alt. Er dörf bald i Chindsgi.'],
 'regen':['Es rägnet. D Chüe säged, das seg nume Mineralwasser vo obe.','Bi dem Räge wachst s Graas so schnäll, dass d Chüe hinedrii renned.'],
 'schnee':['Es schneit! Bitte käini Schneemane uf de Straass boue.','So vil Schnee! Mini wiissi Chue isch sit hüt am Morge unsichtbar.'],
 'nacht':['Es isch spaat. D Chüe schlaafed, also bitte liislig hupe.'],
 'jagd':['Ich ghöre Sirene. Falls das wäge dir isch: Im Stall hetts no es Plätzli frei!','Wer grad vo de Polizei verfolgt wird: S Blinke nöd vergässe!'],
 'ruhig':['Es isch verdächtig ruehig uf de Straasse. Faart da öpper öppe aaständig?']}
ROCK={
 'an':['Passrock F M! Da isch de Röbi, und min Verstercher gaat bis elf!','Du losisch Passrock F M. Fäischter abe, Musig ue!'],
 'lied.kehrenrock':['Achtung, jetz chunnt de Haarnadlerock! Vierezwänzg Cheere und käi Bräms!','Die Gitarre isch uf zwäituusig Meter über Meer gstimmt worde. Fascht.'],
 'lied.gotthard':['Jetz de Gotthard, luut und ooni Stau! Das gits nume bi öis.','Da chunnt de Gotthard-Hammer. Tüüfelsbrugg, häb di fescht!'],
 'lied.grimsel':['Jetz wirds fiischter: De Grimsel-Chracher! Bitte d Murmeltier zuetecke.','Das Lied isch so schwer, dass mers mit em Chraan i de Sänder glupft händ.'],
 'so':['Öise Schlagzüüger suecht sini Stäcke. Waarschinlich hät si wider de Hund.','Letschthi hät e Lawine aaglüüte. Si hät öis z luut gfunde.','Rocker brämsed au für Schnägge. Aber mit Stil!','E Fraag: Was isch schnäller als es Kart? Antwort: Es Kart mit Musig!','S Müeti loset au zue. Hoi Mami! Ja, ich ha s Zimmer uufgruumt.','De Bassischt hät geschter de Sächsertritt güebt. Jetz bruucht er es Pfläschterli.','Luftgitarre am Stüür isch verbotte. Mit de Zeeche zellts aber nöd.','Hörerposcht! De Kevin schribt: Liisliger bitte. Näi, Kevin.'],
 'regen':['Es rägnet! D Schiibewüscher wipped scho im Takt.','Räge isch nume Applaus vo obe!'],
 'schnee':['Schnee uf em Pass! Ab jetz häissts rocke und rutsche.'],
 'nacht':['Dusse dunkel, dine luut. So mues das sii!'],
 'jagd':['Hinder dir häts Blauliecht? Das isch di bescht Liechtshow vom Aabig!','E Verfolgigsjagd bruucht di richtig Musig. Bitte sehr!'],
 'ruhig':['Sit Minute käin äinzige Chlapf. Bisch iigschlaafe?']}
VERKEHR={
 'auf':['Achtung, e Verchersmäldig.','Verchersmäldig! Bitte alli aaschnalle.','Da isch d Vercherszentrale, läider scho wider.','Mir underbräched für e Dursag.','Es isch wider passiert.'],
 'haus':['isch es Huus umgheit. Es isch vorher guet gstande.','fäält sit grad ebe es Huus. Hiiwiis nimmt de Abwart entgäge.','hät öpper es Huus seer gründlich glüftet.','wird us eme Huus grad en Parkplatz.'],
 'knall':['häts luut gchlöpft. Es isch käis Gwitter gsi.','flüüged Täil dur d Luft. Bitte de Chopf iizie!','macht öpper Füürwerch. De erscht Auguscht isch aber no wiit ewägg.'],
 'wagen':['isch es Fahrzüüg i vili chliini Fahrzüüg zerläit worde.','suecht öpper sis Auto. Es liit überall es bitzeli.','isch es Auto i d Luft gfloge. Allne gaats guet, nume em Lack nöd.'],
 'auto':['spilt öpper Putschauto. Das isch aber e Straass!','isch es Auto verschmützlet worde, und zwar mit de Stoossstange.','sammlet öpper Chrätzer. Er hät bald s ganze Album voll.'],
 'bus':['isch en Bus grammt worde. De Faargäscht isch de Znüni abem Schooss gheit.','isch en Bus verbüült. De Faarplan ischs au.'],
 'lkw':['isch en Laschtwage aagrämplet worde. Zwölf Palett Jogurt sind jetz Milchshake.','hät sich öpper mit eme Laschtwage aagläit. De Laschtwage hät gwunne.'],
 'traktor':['isch en Traktor gschupft worde. De Puur schimpft bis is Nachbersdorf.','liit Höi uf de Straass. De Traktor cha nüt defür.'],
 'velo':['isch es Zwäirad verchlüpft worde. Es lüütet jetz no.','isch öpper emene Zwäirad z nööch choo. Abstand, bitte!'],
 'polizei':['isch usgrächnet d Polizei grammt worde. Seer schlau isch das nöd gsi.','hät en Striifewage e nöii Büüle. D Polizei findt das nöd luschtig.'],
 'boot':['isch es Boot grammt worde. De Vortritt gilt au uf em Wasser!','sind jetz alli nass. Tschuld isch es rasends Boot.','schwümmt en Huet im Kanal. De Bsitzer schimpft denäbed.'],
 'baum':['isch en Baum umgfaare worde. De Spächt isch jetz obdachlos.','liit Holz uf em Wääg. De Förschter schribt e langi Lischte.','hät en Baum de Vortritt nöd überchoo.'],
 'sperre':['hät öpper e Straassesperri nöd gsee. Obwol si root und wiiss gsi isch!','isch en Abschrankig zu Zahstocher verarbäitet worde.'],
 'jagd':['laufft e Verfolgigsjagd. Bitte Platz mache und winke!','suecht d Polizei es seer schnälls Fahrzüüg. Falls du s bisch: Hoi!'],
 'weg':['hät d Polizei öpper us de Auge verloore. Si lueget jetz hinder jede Busch.','isch öpper ab. D Polizei macht zerscht emal Kafipause.'],
 'knast':['händ d Handschälle klickt. Zum Znacht gits Wasser und Chnäckebrot.','hockt öpper hinder Gitter und tänkt über s Tämpolimit naa.'],
 'streifen':['hät öpper am Fuessgängersträife nöd aaghalte. De Lotse isch seer enttüüscht.'],
 'heli':['flüügt es Auto umenand. Näi, mir händ nöd träumt.','hät en Vogel Aazäig gmacht. Es Auto hät en überholt.'],
 'surf':['faart es Auto über s Wasser. D Änte sind empört.'],
 'tauch':['isch es Auto undertaucht. D Fisch bitted um Rue.'],
 'schluss':['Bitte faared vorsichtig. Du au!','Wer isch das gsi? Mir händ da so en Aanig.','Mee dezue, sobald sich de Rauch verzoge hät.','Und jetz zrugg zur Musig.','D Entschuldigung bitte schriftlich und i Schöönschrift.','De Schuldig loset vermuetlich grad zue.']}
# Vor dem Ortsnamen, sonst «Bi»
ORT={'Klausenpass':'Uf em Chlausepass','Sattelegg':'Uf de Sattelegg','Ibergeregg':'Uf de Ibergeregg','Pragelpass':'Uf em Pragelpass','Urnerboden':'Uf em Urnerbode','Gotthardpass':'Uf em Gotthardpass','Oberalppass':'Uf em Oberalppass','Furkapass':'Uf em Furkapass','Schöllenen':'I de Schöllene','Tremola':'I de Tremola','Muotathal':'Im Muotathal','Klöntal':'Im Klöntal'}

# Verhältniswörter vor Ortsnamen im Süden
def ort(n,a):
    if n in ORT:return ORT[n]
    for d,m in(('Auf dem Pass von ','Uf em Pass vo '),('Auf dem ','Uf em '),('Auf der ','Uf de '),('Bei der ','Bi de '),('Beim ','Bim '),('Bei ','Bi '),('Draussen in der ','Dusse i de '),('Vor der ','Vor de '),('In der ','I de '),('Vor ','Vor '),('In ','I '),('Im ','Im '),('Am ','Am '),('Auf ','Uf ')):
        if a.startswith(d):return m+a[len(d):]
    raise ValueError(a)
