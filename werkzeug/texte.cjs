// Sammelt alle sichtbaren deutschen Texte aus index.html und controller.html und meldet, was in sprachen/*.js noch fehlt.
// Aufruf: node werkzeug/texte.cjs [--liste]   (braucht einmalig «npm i -g acorn acorn-walk» oder NODE_PATH dorthin)
// Radio, Namen, Schilder in der Landschaft und ältere Einträge in NEUES bleiben absichtlich deutsch, siehe OHNE.
const fs=require('fs'),path=require('path'),ac=require('acorn'),wk=require('acorn-walk'),R=path.join(__dirname,'..'),L=['en','fr','it'];
const OHNE=new Set(fs.readFileSync(path.join(__dirname,'texte-ohne.txt'),'utf8').split('\n'));
const H='\u0001',texte=new Map();
// Lücken heissen {}. Mehrere hintereinander zählen als eine, wie in sprache.js
const rein=(t,wo)=>{for(let x of t.replace(/<[^>]*(>|$)/g,'\u0002').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').split('\u0002')){x=x.replace(/\s+/g,' ').trim().replace(/(\u0001)+/g,'{}');
  if(!/[A-Za-zÄÖÜäöüß]{2}/.test(x.replace(/\{\}/g,''))||/[;=]|=>|\{[^}]|gl_|vec[234]|#include|^[#.]|px |^M-?\d|^sha384|[(,]#/.test(x)||OHNE.has(x))continue;if(!texte.has(x))texte.set(x,wo)}};
const attribute=(t,wo)=>{for(const m of t.matchAll(/(?:aria-label|title|placeholder|alt)="([^"]*)"/g))rein(m[1],wo)};
for(const d of['index.html','controller.html']){
  const src=fs.readFileSync(path.join(R,d),'utf8'),zeile=i=>d[0]+(src.slice(0,i).split('\n').length);
  const an=src.indexOf('<body');src.slice(an).replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g,m=>m.replace(/[^\n]/g,'')).split('\n').forEach((z,i)=>{const wo=d[0]+(src.slice(0,an).split('\n').length+i);rein(z,wo);attribute(z,wo)});
  for(const m of src.matchAll(/<script(?![^>]*src)([^>]*)>([\s\S]*?)<\/script>/g)){
    const vor=src.slice(0,m.index+m[0].indexOf(m[2])).split('\n').length-1,ast=ac.parse(m[2],{ecmaVersion:'latest',sourceType:m[1].includes('module')?'module':'script',locations:true});
    wk.fullAncestor(ast,(n,_,a)=>{const p=a[a.length-2],wo=d[0]+(vor+n.loc.start.line);if(a.some(x=>x.type==='VariableDeclarator'&&(x.id.name==='NEUES')))return;
      const q=x=>x.type==='TemplateLiteral'?x.quasis.map(y=>y.value.cooked).join(H):x.type==='Literal'?String(x.value):H,s=t=>{attribute(t,wo);rein(t,wo)};
      if(n.type==='TemplateLiteral'&&p?.type!=='TaggedTemplateExpression'&&!(p?.type==='BinaryExpression'&&p.operator==='+'))s(q(n));
      else if(n.type==='BinaryExpression'&&n.operator==='+'&&!(p?.type==='BinaryExpression'&&p.operator==='+')){const f=x=>x.type==='BinaryExpression'&&x.operator==='+'?[...f(x.left),...f(x.right)]:[x],l=f(n);if(l.some(x=>x.type!=='Literal'||typeof x.value==='string')&&l.some(x=>x.type==='TemplateLiteral'||typeof x.value==='string'))s(l.map(q).join(''))}
      else if(n.type==='Literal'&&typeof n.value==='string'&&!(p?.type==='BinaryExpression')&&!(p?.type==='Property'&&p.key===n&&!p.computed)&&/[A-ZÄÖÜ «]/.test(n.value)&&!/^[a-z]+[A-Z]\w*$/.test(n.value))s(n.value)})}}
if(process.argv.includes('--liste')){for(const[t,w]of texte)console.log(w+'\t'+t);process.exit()}
let fehlt=0;const luecken=t=>(t.match(/\{\d?\}/g)||[]).length;
for(const l of L){let W;new Function('window',fs.readFileSync(path.join(R,'sprachen',l+'.js'),'utf8'))({SPRACHE:{da:(_,w)=>W=w}});
  for(const[t,w]of texte)if(!(t in W)){fehlt++;console.log(`${l} fehlt (${w}): ${t}`)}
  for(const t in W)if(luecken(W[t])>luecken(t))console.log(`${l} zu viele Lücken: ${t}`)}
console.log(fehlt?`${fehlt} Übersetzungen fehlen.`:`Alle ${texte.size} Texte sind übersetzt.`);process.exitCode=+!!fehlt;
