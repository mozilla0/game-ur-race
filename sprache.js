// Mehrsprachigkeit. Im Code stehen alle Texte auf Deutsch, dieses Skript übersetzt sie erst beim Anzeigen.
// Die Wörterbücher liegen in sprachen/en.js, fr.js und it.js: deutscher Text -> Übersetzung, {} steht für eine Lücke (Zahl, Name, anderer Text).
// {1} und {2} in der Übersetzung vertauschen Lücken. Fehlt ein Text, bleibt er deutsch. Was fehlt, zeigt node werkzeug/texte.cjs.
// Auf Deutsch läuft hier nichts mit. Elemente mit data-de bleiben immer deutsch.
(()=>{
const L=['de','fr','it','en'],HTML={de:'de-CH',fr:'fr-CH',it:'it-CH',en:'en'},ATTR=['aria-label','title','placeholder','alt'];
const hier=document.currentScript.src.replace(/[^/]*$/,''),lies=()=>{try{return localStorage.getItem('sprache')}catch(e){}};
const vonSelbst=()=>{for(const n of navigator.languages||[navigator.language||'']){const l=n.slice(0,2).toLowerCase();if(L.includes(l))return l;if(/^(rm|gsw)\b/i.test(n))return'de'}return'en'};
let l=lies();if(!L.includes(l))l=vonSelbst();
const BUCH={},wartet={},text=new WeakMap(),attr=new WeakMap();let W=null,M=[],zwischen=new Map(),waechter=null;
const flucht=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
function stelle(b){ // Muster mit Lücken vorbereiten, die genausten zuerst
  zwischen=new Map();W=b?.w||null;if(!b){M=[];return}
  M=b.m??=Object.keys(b.w).filter(t=>t.includes('{}')).map(t=>{const s=t.split('{}');return{r:null,s,n:s.join('').replace(/[^A-Za-zÄÖÜäöü]/g,'').length,k:s.reduce((a,b)=>b.length>a.length?b:a),u:b.w[t]}}).filter(m=>m.n>1).sort((a,b)=>b.n-a.n)}
const fuelle=(u,g)=>{let i=0;return u.replace(/\{(\d?)\}/g,(_,n)=>g[n?n-1:i++]??'')};
function muster(t,von,bis){for(const m of M){if(m.n>=von)continue;if(m.n<bis)break;if(!t.includes(m.k))continue;m.r??=new RegExp('^'+m.s.map(flucht).join('([\\s\\S]*?)')+'$');const g=m.r.exec(t);if(g)return fuelle(m.u,g.slice(1).map(tr))}}
const ganz=x=>Object.hasOwn(W,x)?W[x]:muster(x,1e9,12);
function teile(t,trenner){ // zerlegt zusammengesetzte Texte, immer das längste bekannte Stück am Stück
  const l=t.split(trenner);if(l.length<2)return;let u='',neu=false;
  for(let i=0;i<l.length;){let e=l.length,x,y;for(;e>i+1;e-=2){if(!i&&e===l.length)continue;x=l.slice(i,e).join('');y=ganz(x);if(y!==undefined)break}if(y===undefined){e=i+1;x=l[i];y=tr(x)}neu||=x!==y;u+=y+(l[e]||'');i=e+1}
  return neu?u:undefined}
const ende=x=>{const m=/^(.+?)( …|[.!:])$/.exec(x);if(m&&Object.hasOwn(W,m[1]))return W[m[1]]+(l==='fr'&&/[!:]/.test(m[2])?'\u00a0':'')+m[2]};
function tr(t){ // ein deutscher Text -> Übersetzung, oder der Text selbst
  if(!W||!t||!/[A-Za-zÄÖÜäöü]/.test(t))return t;const da=zwischen.get(t);if(da!==undefined)return da;
  let[,a,k,e]=/^(\s*)([\s\S]*?)(\s*)$/.exec(t),x=k.replace(/\s+/g,' ');let u=ganz(x)??teile(x,/((?<=[.!?…]) | · )/)??muster(x,12,2)??teile(x,/((?<=:) )/)??teile(x,/(, )/)??ende(x);
  if(u===undefined){u=k;if(SPRACHE.fehlt)SPRACHE.fehlt.add(x)}if(/^[.,]/.test(u))a='';u=a+u+e;if(zwischen.size>3000)zwischen.clear();zwischen.set(t,u);return u}
const zeige=d=>{const u=tr(d);return u!==d&&/^[A-ZÄÖÜ]/.test(d)?u[0].toUpperCase()+u.slice(1):u}; // für sich stehende Texte beginnen gross
function knoten(n){const r=text.get(n),d=r&&n.data===r.n?r.d:n.data,u=zeige(d);if(u!==d)text.set(n,{d,n:u});else if(r)text.delete(n);if(n.data!==u)n.data=u}
function eigenschaft(e,a){const w=e.getAttribute(a);if(w===null)return;let r=attr.get(e);if(!r)attr.set(e,r={});const d=r[a]&&r[a].n===w?r[a].d:w,u=zeige(d);r[a]={d,n:u};if(u!==w)e.setAttribute(a,u)}
const zu=e=>!e||!!e.closest?.('[data-de],script,style');
function baum(w){
  if(w.nodeType===3){if(!zu(w.parentElement))knoten(w);return}if(w.nodeType!==1&&w.nodeType!==9||w.nodeType===1&&zu(w))return;
  const g=document.createTreeWalker(w,5,n=>n.nodeType===1&&(n.localName==='script'||n.localName==='style'||n.hasAttribute('data-de'))?2:1);
  for(let n=g.currentNode;n;n=g.nextNode())if(n.nodeType===3)knoten(n);else if(n.nodeType===1)for(const a of ATTR)if(n.hasAttribute(a))eigenschaft(n,a)}
function beobachte(){if(waechter)return;waechter=new MutationObserver(l=>{for(const m of l)if(m.type==='childList')for(const n of m.addedNodes)baum(n);else if(m.type==='characterData'){if(!zu(m.target.parentElement))knoten(m.target)}else if(!zu(m.target))eigenschaft(m.target,m.attributeName)});
  waechter.observe(document,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:ATTR})}
function an(){stelle(BUCH[l]);document.documentElement.lang=HTML[l];if(W)beobachte();if(waechter)baum(document)}
const SPRACHE=window.SPRACHE={alle:L,get l(){return l},tr,
  da(n,w){BUCH[n]={w};wartet[n]?.();if(n===l)an()},
  // der deutsche Text eines Elements, auch wenn es gerade übersetzt dasteht
  ur(e){if(!waechter)return e.textContent;const c=e.firstChild;if(!c)return'';if(c.nodeType===3&&!c.nextSibling){const r=text.get(c);return r&&r.n===c.data?r.d:c.data}return[...e.childNodes].map(n=>n.nodeType===3?(r=>r&&r.n===n.data?r.d:n.data)(text.get(n)):n.nodeType===1?SPRACHE.ur(n):'').join('')},
  async setze(n){if(!L.includes(n))return;
    if(n!=='de'&&!BUCH[n]){const ok=await new Promise(f=>{wartet[n]=()=>f(true);const s=document.createElement('script');s.src=hier+'sprachen/'+n+'.js';s.onerror=()=>{s.remove();f(false)};document.head.append(s)});if(!ok)return false}
    l=n;try{localStorage.setItem('sprache',n)}catch(e){}an();return true}};
if(/[?&]texte\b/.test(location.search))SPRACHE.fehlt=new Set(); // zum Prüfen: sammelt Texte ohne Übersetzung
document.documentElement.lang=HTML[l];
// Beim Laden der Seite blockiert das Wörterbuch kurz, damit nie zuerst Deutsch aufblitzt
if(l!=='de'){const u=hier+'sprachen/'+l+'.js';if(document.readyState==='loading')document.write('<script src="'+u+'"><\/script>');else SPRACHE.setze(l)}
})();
