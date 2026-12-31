// Nimmt die Standbilder fürs Startmenü auf (Ordner start), so wie der bewegte Hintergrund beginnt.
// Braucht Playwright.  Aufruf:  node werkzeug/standbilder.cjs /pfad/zu/rohbildern gotthard klausen susten furka oberalp grimsel linth ch it ve
// Danach je Bild:  convert roh.png -quality 72 -define webp:method=6 start/name.webp
// Die kleinen Bilder auf den Knöpfen (Ordner start/klein, 480x300) sind Ausschnitte aus den Bildern im Ordner bilder
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const R=path.join(__dirname,'..'),ty={html:'text/html',js:'text/javascript',json:'application/json',webp:'image/webp',mp3:'audio/mpeg',woff2:'font/woff2'};
(async()=>{const s=http.createServer((q,a)=>{const u=decodeURIComponent(q.url.split('?')[0]),f=path.join(R,u==='/'?'index.html':u);if(!fs.existsSync(f)){a.writeHead(404);return a.end()}let b=fs.readFileSync(f);if(f.endsWith('index.html')){b=b.toString();const i=b.lastIndexOf('</script>');b=b.slice(0,i)+'\nwindow.__e=x=>eval(x);manuell=true;\n'+b.slice(i)}a.writeHead(200,{'content-type':ty[f.split('.').pop()]||'application/octet-stream'});a.end(b)}).listen(0);await new Promise(r=>s.on('listening',r));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const n of process.argv.slice(3)){const frei=n.length===2,t0=Date.now(),c=await b.newContext({viewport:{width:1600,height:900},serviceWorkers:'block'}),p=await c.newPage();p.on('pageerror',e=>console.log('FEHLER',e.message));
await p.addInitScript(l=>{for(const k in l)localStorage.setItem(k,l[k])},{art:frei?'frei':'rennen',region:frei?n:'ch',strecke:frei?'gotthard':n,wetter:'schoen',grafik:'3'});
await p.goto('http://localhost:'+s.address().port+'/');await p.waitForFunction(()=>window.__e&&!document.body.classList.contains('boot'),null,{timeout:60000});await p.evaluate(()=>__e('ladeOrt()'));await p.waitForLoadState('networkidle').catch(()=>{});
await p.evaluate(()=>{__e('for(let i=0;i<30;i++)schritt(1/60);belebe(.1)');for(let i=0;i<3;i++)__e('zeichne()');for(const e of document.body.children)if(e.id!=='c')e.style.visibility='hidden';document.querySelectorAll('#menu *').forEach(e=>e.style.visibility='hidden')});
await p.evaluate(()=>{__e('zeichne()')});await p.screenshot({path:path.join(process.argv[2],n+'.png'),timeout:120000});console.log(n,Date.now()-t0,await p.evaluate(()=>__e('[grafik,wid,modus].join()')));await c.close()}
await b.close();s.close()})();
