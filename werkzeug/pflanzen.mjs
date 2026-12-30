// Fotografiert die Tannen und das Gras aus 3D-Modellen von Poly Haven (CC0) auf flache Karten: Farbe mit Umriss und dazu die Richtung der Oberfläche.
// Aufruf:  PROBEN=/pfad node werkzeug/pflanzen.mjs /pfad/zu/rohbildern
// Im Ordner PROBEN liegen fir_sapling_medium/1k und grass_medium_01/1k aus zuujis-cc0/polyhaven-models-nature und -2, dazu three (npm).
// Danach:  python3 werkzeug/fotos.py /pfad/zu/rohbildern texturen  verkleinert die Rohbilder und schreibt sie als WebP nach texturen.
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';
const {chromium}=createRequire(import.meta.url)(process.env.PLAYWRIGHT||'playwright');
const P=process.env.PROBEN,ZIEL=process.argv[2];
const SEITE=`<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';import{GLTFLoader}from '/three/examples/jsm/loaders/GLTFLoader.js';
const r=new T.WebGLRenderer({preserveDrawingBuffer:true,alpha:true,antialias:false});r.outputColorSpace=T.LinearSRGBColorSpace;r.setClearColor(0,0);document.body.append(r.domElement);
const stoff=(map,art,o)=>new T.ShaderMaterial({side:T.DoubleSide,uniforms:{t:{value:map},uv_:{value:new T.Vector4(map.repeat.x,map.repeat.y,map.offset.x,map.offset.y)},s:{value:o.s},b:{value:o.b||1},h:{value:o.h},gras:{value:o.gras||0}},
 vertexShader:'varying vec2 u;varying vec3 w,n;uniform vec4 uv_;void main(){u=uv*uv_.xy+uv_.zw;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*p;}',
 fragmentShader:'varying vec2 u;varying vec3 w,n;uniform sampler2D t;uniform float s,b,h,gras;void main(){vec3 c=texture2D(t,u).rgb;float l=max(c.r,max(c.g,c.b));if(l<s)discard;'+(art==='farbe'?
  'float y=clamp(w.y/h,0.,1.),q=length(w.xz)/(b*(1.05-y)+.15);float ao=gras>.5?mix(.38,1.,smoothstep(0.,.6,y)):mix(.34,1.,smoothstep(.15,.95,q));gl_FragColor=vec4(pow(c*ao,vec3(1./2.2)),1.);}':
  'vec3 a=normalize(vec3(w.x,.35*length(w.xz)+.1,w.z)),m=normalize(n);if(m.z<0.)m=-m;m=normalize(mix(gras>.5?vec3(0.,1.,.3):a,m,.42));gl_FragColor=vec4(m*.5+.5,1.);}')});
const lade=u=>new Promise((a,b)=>new GLTFLoader().load(u,g=>a(g.scene),0,b));
function bild(sz,w,h,x0,x1,y1){r.setSize(w,h,false);const c=new T.OrthographicCamera(x0,x1,y1,0,-20,20);r.render(sz,c);return r.domElement.toDataURL('image/png').split(',')[1]}
window.baum=async(i,k,art)=>{window.B??=await lade('/p/fir_sapling_medium/1k/fir_sapling_medium_1k.gltf');const n=B.children[i],sz=new T.Scene(),g=n.clone();g.position.set(0,0,0);g.rotation.y=k*Math.PI/3;
 const box=new T.Box3().setFromObject(n),H=box.max.y;g.traverse(o=>{if(o.isMesh){const tw=/twig/.test(o.material.name);o.material=stoff(o.material.map,art,{s:tw?.012:0,b:2.3*H/8.7,h:H})}});sz.add(g);g.updateMatrixWorld(true);const b=H*1.01*.64/2;return bild(sz,1024,1600,-b,b,H*1.01)};
window.gras=async art=>{window.G??=await lade('/p/grass_medium_01/1k/grass_medium_01_1k.gltf');let a=5;const z=()=>(a=a*16807%2147483647)/2147483647,sz=new T.Scene(),l=G.children.filter(n=>/tall|mid|large/.test(n.name));
 for(let i=0;i<70;i++){const n=l[i%l.length].clone();n.position.set((z()-.5)*1.12,0,(z()-.5)*.35);n.rotation.y=z()*6.3;n.scale.setScalar(/tall/.test(n.name)?1+z()*.35:1.1+z()*.7);n.traverse(o=>{if(o.isMesh)o.material=stoff(o.material.map,art,{s:.014,h:.3,gras:1})});sz.add(n)}return bild(sz,2048,768,-.64,.64,.48)};
window.fertig=1</script>`;
const typ={js:'text/javascript',jpg:'image/jpeg',gltf:'model/gltf+json'};
const srv=http.createServer((q,a)=>{const u=decodeURIComponent(q.url);if(u==='/'){a.writeHead(200,{'content-type':'text/html'});return a.end(SEITE)}const f=u.startsWith('/p/')?path.join(P,u.slice(3)):path.join(P,u);if(!fs.existsSync(f)){a.writeHead(404);return a.end()}a.writeHead(200,{'content-type':typ[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(a)}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log('FEHLER',e.message));p.on('console',m=>m.type()==='error'&&console.log(m.text()));
await p.goto(`http://localhost:${srv.address().port}/`);await p.waitForFunction(()=>window.fertig);
const sp=(n,d)=>fs.writeFileSync(`${ZIEL}/${n}.png`,Buffer.from(d,'base64'));
for(const art of['farbe','richtung']){sp('gras-'+art,await p.evaluate(a=>gras(a),art));for(let i=0;i<3;i++)for(let k=0;k<3;k++)sp(`baum${i}${k}-${art}`,await p.evaluate(([i,k,a])=>baum(i,k,a),[i,k,art]))}
await b.close();srv.close();
