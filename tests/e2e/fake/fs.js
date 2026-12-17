const S=window.__DB, L=[];
const DEL={__del:1};
let seq=0;
export const deleteField=()=>DEL;
export const getFirestore=()=>({});
export const doc=(db,...p)=>{ if(db&&db.t==='c'){p=[db.path,'auto'+(++seq)+Date.now().toString(36)];} const path=p.join('/');return {t:'d',path,id:path.split('/').pop()}};
export const collection=(db,...p)=>({t:'c',path:p.join('/')});
export const collectionGroup=(db,name)=>({t:'g',name});
export const where=(f,op,v)=>({f,op,v});
export const query=(base,...w)=>({t:'q',base,w});
const mkref=k=>{const parts=k.split('/');return {id:parts[parts.length-1],path:k,parent:{id:parts[parts.length-2],parent:{id:parts[parts.length-3]}}}};
const dsnap=r=>({id:r.id,ref:mkref(r.path),exists:()=>S[r.path]!==undefined,data:()=>S[r.path]&&JSON.parse(JSON.stringify(S[r.path]))});
const kids=c=>Object.keys(S).filter(k=>k.startsWith(c+'/')&&!k.slice(c.length+1).includes('/'));
const groupKids=n=>Object.keys(S).filter(k=>{const p=k.split('/');return p.length%2===0&&p[p.length-2]===n});
function qsnap(r){
  let keys;
  if(r.t==='c')keys=kids(r.path);else if(r.t==='g')keys=groupKids(r.name);
  else {keys=r.base.t==='g'?groupKids(r.base.name):kids(r.base.path);keys=keys.filter(k=>r.w.every(w=>w.op==='=='?S[k][w.f]===w.v:true))}
  const docs=keys.map(k=>dsnap({path:k,id:k.split('/').pop()}));return{docs,size:docs.length,forEach:f=>docs.forEach(f)}
}
const snap=r=>r.t==='d'?dsnap(r):qsnap(r);
const rel=(r,path)=>{if(!path)return true;const par=path.slice(0,path.lastIndexOf('/')),cname=par.split('/').pop();
  if(r.t==='d')return r.path===path;if(r.t==='c')return r.path===par;if(r.t==='g')return r.name===cname;return rel(r.base,path)};
const fire=path=>setTimeout(()=>L.slice().filter(l=>rel(l.r,path)).forEach(l=>l.cb(snap(l.r))),0);
export const onSnapshot=(r,cb,err)=>{const l={r,cb};L.push(l);setTimeout(()=>cb(snap(r)),0);return()=>{const i=L.indexOf(l);if(i>=0)L.splice(i,1)}};
const clean=o=>{for(const k in o)if(o[k]===DEL)delete o[k];return o};
const deny=(op,path)=>{const f=window.__DENY;if(f&&f(op,path)){const e=new Error('denied');e.code='permission-denied';throw e}};
export const setDoc=async(r,d,o)=>{deny('set',r.path);S[r.path]=clean(o&&o.merge?{...(S[r.path]||{}),...d}:{...d});window.__W.push(['set',r.path,JSON.parse(JSON.stringify(d,(k,v)=>v===DEL?'__DEL__':v))]);fire(r.path)};
export const updateDoc=async(r,d)=>{deny('upd',r.path);if(!S[r.path]){const e=new Error('nf');e.code='not-found';throw e}S[r.path]=clean({...S[r.path],...d});window.__W.push(['upd',r.path,d]);fire(r.path)};
export const addDoc=async(c,d)=>{const id='n'+(++seq);deny('add',c.path);S[c.path+'/'+id]=d;window.__W.push(['add',c.path,d]);fire(c.path+'/'+id);return{id}};
export const deleteDoc=async r=>{deny('del',r.path);delete S[r.path];window.__W.push(['del',r.path]);fire(r.path)};
export const getDoc=async r=>dsnap(r);export const getDocs=async c=>qsnap(c);
export const writeBatch=()=>{const ops=[];return{set:(r,d,o)=>ops.push(()=>setDoc(r,d,o)),update:(r,d)=>ops.push(()=>updateDoc(r,d)),delete:r=>ops.push(()=>deleteDoc(r)),commit:async()=>{if(window.__DENY_BATCH)throw Object.assign(new Error('denied'),{code:'permission-denied'});for(const f of ops)await f()}}};
