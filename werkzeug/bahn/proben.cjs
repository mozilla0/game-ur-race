// Tastet den Boden des Spiels ab (braucht Playwright): node proben.cjs reuss,700,-2350,150,380,8 egg,900,100,120,120,8 sattel,900,3300,130,120,8 andermatt,1500,-5000,130,130,8
// Danach plant python3 plan.py daraus und aus wege.json die Datei bahn.json, die nach welt/ gehört.
const H=require('./hilfe.cjs'),fs=require('fs');(async()=>{const h=await H({repo:process.env.REPO});for(const a of process.argv.slice(2)){const[n,x0,z0,nx,nz,s]=a.split(',').map((v,i)=>i?+v:v);
const r=await h.p.evaluate(([x0,z0,nx,nz,s])=>{const o=[];for(let b=0;b<nz;b++)for(let a=0;a<nx;a++){const x=x0+a*s,z=z0+b*s,w=__t.eval('bodenRoh')(x,z),y=__t.wasserBei(x,z);o.push(+w.h.toFixed(2),+w.d.toFixed(1),w.i>=0?+__t.eval('S')[w.i].y.toFixed(2):-999,__t.eval('bodenArt')(x,z),y===null?-999:y)}return o},[x0,z0,nx,nz,s]);fs.writeFileSync(n+'.json',JSON.stringify({x0,z0,nx,nz,s,d:r}))}
console.log(h.err);await h.zu()})()
