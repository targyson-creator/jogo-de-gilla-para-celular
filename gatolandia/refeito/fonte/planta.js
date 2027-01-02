// lay.js W : planta do mapa W (caixas do box() com material + todas as malhas paradas) -> W_lay.json
const {chromium}=require('playwright');const fs=require('fs');const W=process.argv[2];
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage({viewport:{width:640,height:400}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/supabase/,r=>r.abort());const T=fs.readFileSync('/home/user/jogo-de-gilla-para-celular/orbita/three.min.js');
await pg.route(/cdnjs.*three/,r=>r.fulfill({body:T,contentType:'application/javascript'}));await pg.route(/\/(luz|refeito)\//,r=>r.abort());
await pg.addInitScript(w=>{localStorage.setItem('gl-player',JSON.stringify({n:'Teste',c:1,h:0,f:0,o:0,w,s:11}));localStorage.setItem('gl-cfg',JSON.stringify({bud:0}))},W);
await pg.goto('file:///home/user/jogo-de-gilla-para-celular/gatolandia/index.html');await pg.waitForTimeout(2500);
await pg.evaluate(()=>{const a=document.getElementById('aGuest');a&&a.click()});await pg.waitForTimeout(500);
await pg.evaluate(w=>{const bt=document.querySelector('button[data-w="'+w+'"]');bt&&bt.click()},W);await pg.waitForTimeout(300);
await pg.evaluate(()=>{window.__BX=[];
 begin();window.__K=rwCands()});
const snap=()=>pg.evaluate(()=>{const M={};const sc=window._g().scene;sc.updateMatrixWorld(true);sc.traverse(o=>{if(!o.isMesh)return;let v=true;for(let p=o;p;p=p.parent)if(!p.visible)v=false;const m=o.material;
 M[o.uuid]=o.matrixWorld.elements.map(x=>x.toFixed(3)).join()+(Array.isArray(m)?'':(m.color?m.color.getHex():'')+':'+m.opacity)+v+(o.isInstancedMesh?Array.from(o.instanceMatrix.array.slice(0,48)).map(x=>x.toFixed(2)).join():'')});return M});
await pg.waitForTimeout(800);const A=await snap();await pg.waitForTimeout(10000);const B=await snap();
const out=await pg.evaluate(([A,B])=>{const g=window._g(),sc=g.scene,me=g.me;const dyn=o=>A[o.uuid]!==B[o.uuid]||!A[o.uuid];
 const rootOf=o=>{let r=o;while(r.parent&&r.parent!==sc)r=r.parent;return r};const bad=new Set();sc.traverse(o=>{if(o.isMesh&&dyn(o))bad.add(rootOf(o))});
 if(me)bad.add(me.m.g);const bud=g.BUD&&g.BUD();if(bud)bad.add(bud.g);
 const mk=m=>Object.keys(window.__MAT).find(k=>window.__MAT[k]===m)||'';const kmap=new Map(window.__K.map(([o,k])=>[o,k]));
 const ms=[];sc.traverse(o=>{if(!o.isMesh||!o.geometry)return;let v=true;for(let p=o;p;p=p.parent)if(!p.visible)v=false;if(!v)return;
  const m=Array.isArray(o.material)?o.material[0]:o.material;const e={u:o.uuid,t:o.geometry.type,pa:o.geometry.parameters||null,mw:o.matrixWorld.elements.map(x=>+x.toFixed(4)),mat:mk(m),c:m.color?m.color.getHexString():'',
   basic:!!m.isMeshBasicMaterial,tr:!!m.transparent,sh:!!m.isShaderMaterial,em:m.emissive?m.emissive.getHexString():'',st:!(dyn(o)||bad.has(rootOf(o))),k:kmap.get(o)||null,root:rootOf(o)===o?'':(rootOf(o).name||rootOf(o).type)+':'+rootOf(o).uuid.slice(0,6),
   map:!!(m.map),nv:o.geometry.attributes.position?o.geometry.attributes.position.count:0};
  if(o.isInstancedMesh){e.inst=[];const mi=new THREE.Matrix4(),mw=new THREE.Matrix4();for(let k=0;k<o.count;k++){o.getMatrixAt(k,mi);mw.multiplyMatrices(o.matrixWorld,mi);e.inst.push(mw.elements.map(x=>+x.toFixed(3)))}}
  ms.push(e)});
 const bx=window.__BX;window.__BX=null;return {bx,ms}},[A,B]);
fs.writeFileSync(W+'_lay.json',JSON.stringify(out));const st=out.ms.filter(m=>m.st);
console.log(W,'box',out.bx.length,'malhas',out.ms.length,'paradas',st.length,'com chave',st.filter(m=>m.k).length,'ERR',errs.slice(0,2));await b.close()})();
