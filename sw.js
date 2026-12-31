// Macht das Spiel offline spielbar. Neue Dateien in sounds, start, texturen, musik, radio oder welt hier eintragen, sonst fehlen sie offline, bis sie einmal geladen wurden.
const LAGER='kehrenkoenig-66',je=(ordner,endung,namen)=>namen.split(' ').map(n=>`${ordner}/${n}.${endung}`);
const KERN=['./',
  'controller.html','sprache.js',
  ...je('sprachen','js','en fr it'),
  'manifest.webmanifest',
  'icons/icon-192.png',
  'bibliothek/lilita-one-latin-400-normal.woff2',
  'bibliothek/nunito-latin-600-normal.woff2',
  'bibliothek/nunito-latin-800-normal.woff2',
  'bibliothek/peerjs-1.5.5.min.js',
  'bibliothek/qrcode-2.0.4.js',
  'bibliothek/three-0.160.0.min.js',
  'welt/strassen.json','welt/bahn.json',
  'welt/gelaende.bin',
  'welt/venedig.json','welt/venedig.bin',
  'welt/italien.json',
  'welt/italien.bin',
  ...je('start','webp','ch furka gotthard grimsel it klausen linth oberalp susten ve'),
  ...je('start/klein','webp','ch freunde furka gotthard grimsel it klausen linth oberalp susten ve'),
  ...je('texturen','webp','asphalt fels gras gras-richtung himmel-grau himmel-schoen kies pflaster tannen tannen-richtung wiese'),
  ...je('sounds','mp3','alphorn bahn baumbruch baumfall baumstoss blech1 blech2 blitz diesel donner1 donner2 fahrtwind noccio-1 noccio-2 noccio-3 noccio-4 noccio-hupe noccio-start glocke1 glocke2 horn0 horn1 horn2 horn3 hupe kaese kies kiste knall1 knall2 knall3 kuh1 kuh2 los meer motor-hoch motor-leerlauf motor-mittel motor-tief motor-voll nebel oel pflaster passbus regen reifen rollen rumpeln runde schild schildweg schramm sirene start stein toeff treichel1 treichel2 treichel3 turbo velo voegel vorbei wind ziel zikaden zug zughorn')];
const MUSIK=je('musik','mp3','finale furka-basis furka-git furka-hitze furka-lead furka-schlag gotthard-basis gotthard-git gotthard-hitze gotthard-lead gotthard-schlag grimsel-basis grimsel-git grimsel-hitze grimsel-lead grimsel-schlag italien-basis italien-git italien-hitze italien-lead italien-schlag klausen-basis klausen-git klausen-hitze klausen-lead klausen-schlag oberalp-basis oberalp-git oberalp-hitze oberalp-lead oberalp-schlag susten-basis susten-git susten-hitze susten-lead susten-schlag radio-gelato radio-gotthard radio-grimsel radio-italien radio-kehrenrock radio-klausen radio-nebelska radio-oberalp radio-stubete');
const RADIO=l=>[...je('radio/'+l,'mp3','gelato kuh nebel orte-ch orte-it orte-ve rock verkehr'),`radio/${l}/texte.json`];

addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(LAGER).then(c=>c.addAll(KERN.map(u=>new Request(u,{cache:'reload'})))))});
addEventListener('activate',e=>e.waitUntil((async()=>{for(const n of await caches.keys())if(n.startsWith('kehrenkoenig-')&&n!==LAGER)await caches.delete(n);await clients.claim()})()));
// Musik und das Radio in der eingestellten Sprache kommen erst ganz ins Lager, wenn das Spiel als App installiert ist. Die Seite schickt «alles» und die Sprache
addEventListener('message',e=>{const m=/^alles ?(de|en|fr|it)?$/.exec(e.data);if(m)e.waitUntil(caches.open(LAGER).then(async c=>{for(const u of[...MUSIK,...RADIO(m[1]||'de')])if(!await c.match(u))await c.add(u).catch(()=>{})}))});

addEventListener('fetch',e=>{
  const u=new URL(e.request.url),hier=new URL('./',location.href);
  if(e.request.method!=='GET'||e.request.headers.has('range')||!u.href.startsWith(hier.href)||u.pathname.startsWith(hier.pathname+'bilder/'))return;
  const seite=e.request.mode==='navigate'||u.pathname.startsWith(hier.pathname+'welt/'),name=u.pathname===hier.pathname+'index.html'?hier.href:u.origin+u.pathname;
  const lager=caches.open(LAGER);
  const frisch=(async()=>{const a=await fetch(e.request);if(a.status===200){const k=a.clone();lager.then(c=>c.put(name,k)).catch(()=>{})}return a})();
  frisch.catch(()=>{});e.waitUntil(frisch.catch(()=>{}));
  // Seiten und Kartendaten kommen aus dem Netz, damit Neuerungen sofort da sind, bei schlechtem Empfang nach 3 Sekunden aus dem Lager. Alles andere kommt sofort aus dem Lager und wird im Hintergrund erneuert.
  e.respondWith((async()=>{
    const alt=await(await lager).match(name);if(!alt)return frisch;if(!seite)return alt;
    return Promise.race([frisch.catch(()=>alt),new Promise(ok=>setTimeout(ok,3000,alt))]);
  })());
});
