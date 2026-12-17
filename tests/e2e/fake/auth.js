// Firebase Auth simulado com contas, erros e troca de usuário.
const S=()=>window.__AUTH||(window.__AUTH={acc:JSON.parse(JSON.stringify(window.__ACC||{})),fails:0,cb:null,user:null,sent:[],n:0});
const mk=(email,a)=>{const u={uid:a.uid,email,emailVerified:window.__VERIFIED===false?false:a.verified!==false,
  reload:async()=>{if(window.__VERIFY_LATER)u.emailVerified=true},getIdToken:async()=>'t'};return u};
const err=c=>Object.assign(new Error(c),{code:c});
const isMain=a=>!(a&&a.app&&a.app.n);
export const getAuth=app=>({app});
export const onAuthStateChanged=(a,cb)=>{const s=S();s.cb=cb;setTimeout(()=>{
  if(window.__UID===null){s.user=null;cb(null);return}
  const uid=window.__UID||'a1',email=window.__EMAIL||'x@x.com';s.user=mk(email,{uid});window.__USER=s.user;cb(s.user)},0)};
export const isSignInWithEmailLink=()=>false;
export const signOut=async a=>{if(!isMain(a))return;const s=S();s.user=null;window.__USER=null;s.cb&&s.cb(null)};
export const createUserWithEmailAndPassword=async(a,e,p)=>{const s=S();e=String(e).trim();
  if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e))throw err('auth/invalid-email');
  if(String(p).length<6)throw err('auth/weak-password');
  if(s.acc[e.toLowerCase()])throw err('auth/email-already-in-use');
  const uid='nu'+(++s.n);s.acc[e.toLowerCase()]={uid,pw:p};const u=mk(e,{uid,verified:false});
  if(isMain(a)){s.user=u;window.__USER=u;setTimeout(()=>s.cb&&s.cb(u),30)}
  return{user:u}};
export const signInWithEmailAndPassword=async(a,e,p)=>{const s=S();
  if(s.fails>=10)throw err('auth/too-many-requests');
  const x=s.acc[String(e).trim().toLowerCase()];
  if(!x||x.pw!==p){s.fails++;throw err('auth/invalid-credential')}
  s.fails=0;const u=mk(String(e).trim(),x);s.user=u;window.__USER=u;s.cb&&s.cb(u);return{user:u}};
export const sendPasswordResetEmail=async(a,e)=>{S().sent.push(['reset',e])};
export const sendSignInLinkToEmail=async(a,e)=>{S().sent.push(['link',e])};
export const signInWithEmailLink=async()=>{throw err('auth/invalid-action-code')};
export const sendEmailVerification=async()=>{window.__VERIF_SENT=(window.__VERIF_SENT||0)+1};
