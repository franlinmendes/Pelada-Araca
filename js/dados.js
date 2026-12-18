// Pelada Raiz: conexão com o Firebase e sincronização dos dados.
// Login (onUser), assinaturas em tempo real do usuário, dos seus grupos e do
// grupo aberto, escolha e troca de grupo, mensagens de erro.
// ----------------------------------------------------------------------

async function boot() {
  try {
    const B = "https://www.gstatic.com/firebasejs/10.12.2/";
    const [A0, AU, F] = await Promise.all([import(B + "firebase-app.js"), import(B + "firebase-auth.js"), import(B + "firebase-firestore.js")]);
    const app = A0.initializeApp(window.FIREBASE_CONFIG);
    FB = { A0, AU, F, auth: AU.getAuth(app), db: F.getFirestore(app) };
    try {
      const q = new URLSearchParams(location.search).get("g");
      if (q) {
        localStorage.setItem("pr-convite", q);
        history.replaceState(null, "", location.pathname);
      }
    } catch (e) {
    }
    AU.onAuthStateChanged(FB.auth, onUser);
    if (AU.isSignInWithEmailLink(FB.auth, location.href)) finishLink();
  } catch (e) {
    $("#app").innerHTML = '<div class="card">Sem conexão com o servidor. Verifique a internet e recarregue.</div>';
  }
}
function stopMain() {
  mainUnsubs.forEach((u) => u());
  mainUnsubs = [];
  if (rsUnsub) rsUnsub();
  rsUnsub = null;
  subAdmin = false;
}
function stopAll() {
  unsubs.forEach((u) => u());
  unsubs = [];
  stopMain();
  if (rsUnsub) rsUnsub();
  rsUnsub = null;
  subAdmin = false;
}
function onUser(u) {
  USER = u;
  PH = {};
  PHRM = {};
  stopAll();
  ME = null;
  U = {};
  UP = [];
  UI = [];
  FQ = {};
  R = {};
  PL = [];
  RS = {};
  CT = [];
  PRB = [];
  curP = null;
  editU = null;
  usersLoaded = false;
  tab = "peladas";
  G = null;
  GR = null;
  PROF = null;
  MYG = {};
  INV = [];
  CVE = [];
  profLoaded = mygLoaded = invLoaded = false;
  autoDone = false;
  if (u) startSubs();
  render();
}
// ME = cadastro no app + vínculo com o grupo aberto (papéis e dados daquele grupo).
function syncME() {
  if (!PROF) {
    ME = null;
    return;
  }
  const m = myMem();
  ME = { ...PROF, ...m || {}, id: USER.uid, email: PROF.email || USER.email || "" };
  if (m) ME.foto = m.foto;
  if (!m) {
    ME.admin = false;
    ME.mensalista = false;
    ME.status = "";
  }
}
function startSubs() {
  const { F, db } = FB;
  unsubs.push(F.onSnapshot(F.doc(db, "users", USER.uid), (s) => {
    const first = !profLoaded;
    PROF = s.exists() ? { id: s.id, ...s.data() } : null;
    profLoaded = true;
    usersLoaded = true;
    syncME();
    afterLoad();
    first ? render() : softRender();
  }, (e) => {
    console.warn(e);
    profLoaded = true;
    afterLoad();
    render();
  }));
  unsubs.push(F.onSnapshot(F.query(F.collectionGroup(db, "membros"), F.where("uid", "==", USER.uid)), (s) => {
    MYG = {};
    s.forEach((d) => {
      const x = d.data(), gid = x.gid || d.ref.parent.parent.id;
      MYG[gid] = { ...x, gid };
    });
    mygLoaded = true;
    syncME();
    afterLoad();
    softRender();
  }, (e) => {
    console.warn(e);
    mygLoaded = true;
    afterLoad();
    render();
  }));
  const em = (USER.email || "").toLowerCase();
  if (em) unsubs.push(F.onSnapshot(F.query(F.collectionGroup(db, "convites"), F.where("email", "==", em)), (s) => {
    INV = [];
    s.forEach((d) => INV.push({ id: d.id, ...d.data() }));
    invLoaded = true;
    afterLoad();
    softRender();
  }, (e) => {
    console.warn(e);
    invLoaded = true;
    afterLoad();
    render();
  }));
  else invLoaded = true;
}
// Decide o que abrir depois que cadastro, vínculos e convites carregaram.
function afterLoad() {
  if (!profLoaded || !mygLoaded || !PROF) return;
  let code = null;
  try {
    code = localStorage.getItem("pr-convite");
  } catch (e) {
  }
  if (code && !joining) {
    try {
      localStorage.removeItem("pr-convite");
    } catch (e) {
    }
    ;
    joining = true;
    joinByCode(code, true).finally(() => {
      joining = false;
    });
  }
  const ms = Object.values(MYG);
  // Pedido aprovado enquanto a pessoa espera na tela de grupos: se é o único grupo dela, abre sozinho.
  if (!G && autoDone && ms.length === 1 && ms[0].status === "aprovado" && PREV_ST[ms[0].gid] === "pendente" && !INV.length) {
    PREV_ST = {};
    selectGroup(ms[0].gid);
    return;
  }
  PREV_ST = Object.fromEntries(ms.map((m) => [m.gid, m.status]));
  if (!G && !autoDone && invLoaded) {
    autoDone = true;
    // Um único vínculo, já aprovado, e nenhum convite pendente: abre direto. Nenhum ou vários: tela de grupos.
    if (ms.length === 1 && ms[0].status === "aprovado" && !INV.length && !code) {
      selectGroup(ms[0].gid);
      return;
    }
  }
  if (G) {
    const m = MYG[G];
    if (m && m.status === "aprovado") {
      if (!mainUnsubs.length) startMain();
    } else if (mainUnsubs.length) {
      stopMain();
      U = {};
      UP = [];
      UI = [];
      PL = [];
      REG = "";
      closeP();
    }
  }
}
function selectGroup(gid) {
  stopMain();
  closeP();
  G = gid;
  try {
    localStorage.setItem("pr-grupo", gid);
  } catch (e) {
  }
  GR = null;
  U = {};
  UP = [];
  UI = [];
  R = {};
  PL = [];
  PRB = [];
  CT = [];
  GRP = "";
  REG = "";
  CVE = [];
  tab = "peladas";
  editU = null;
  showNew = false;
  FQ = {};
  sentOk = false;
  syncME();
  if (MYG[gid] && MYG[gid].status === "aprovado") startMain();
  render();
  window.scrollTo(0, 0);
}
function toGroups() {
  stopMain();
  closeP();
  G = null;
  GR = null;
  U = {};
  UP = [];
  UI = [];
  PL = [];
  REG = "";
  syncME();
  toggleMenu(false);
  render();
  window.scrollTo(0, 0);
}
function startMain() {
  const { F, db } = FB;
  mainUnsubs.push(F.onSnapshot(F.doc(db, ...gp()), (s) => {
    GR = s.exists() ? { id: s.id, ...s.data() } : null;
    softRender();
  }, (e) => console.warn(e)));
  mainUnsubs.push(F.onSnapshot(F.collection(db, ...gp(), "membros"), (s) => {
    U = {};
    UP = [];
    UI = [];
    s.forEach((d) => {
      const u = { ...d.data(), id: d.id };
      if (u.status === "inativo") UI.push(u);
      else if (u.status === "aprovado") U[d.id] = u;
      else UP.push(u);
    });
    if (ME && ME.admin && !subAdmin) {
      subAdmin = true;
      subscribeAdmin();
    }
    softRender();
  }, (e) => console.warn(e)));
  mainUnsubs.push(F.onSnapshot(F.doc(db, ...gp(), "regras", "geral"), (s) => {
    REG = (s.data() || {}).texto || "";
    softRender();
  }, (e) => console.warn(e)));
  mainUnsubs.push(F.onSnapshot(F.collection(db, ...gp(), "peladas"), (s) => {
    PL = [];
    s.forEach((d) => PL.push({ id: d.id, ...d.data() }));
    PL.sort((a, b) => (b.data || "").localeCompare(a.data || ""));
    softRender();
  }, (e) => console.warn(e)));
}
function subscribeAdmin() {
  const { F, db } = FB;
  mainUnsubs.push(F.onSnapshot(F.collection(db, ...gp(), "ratings"), (s) => {
    R = {};
    s.forEach((d) => R[d.id] = d.data());
    softRender();
  }, (e) => console.warn(e)));
  mainUnsubs.push(F.onSnapshot(F.collection(db, ...gp(), "problemas"), (s) => {
    PRB = [];
    s.forEach((d) => PRB.push({ id: d.id, ...d.data() }));
    PRB.sort((a, b) => (b.ts || 0) - (a.ts || 0));
    softRender();
  }, (e) => console.warn(e)));
  mainUnsubs.push(F.onSnapshot(F.doc(db, ...gp(), "config", "contatos"), (s) => {
    const d = s.data() || {};
    CT = d.lista || [];
    GRP = d.grupo || "";
    softRender();
  }, (e) => console.warn(e)));
  mainUnsubs.push(F.onSnapshot(F.collection(db, ...gp(), "convites"), (s) => {
    CVE = [];
    s.forEach((d) => CVE.push({ id: d.id, ...d.data() }));
    CVE.sort((a, b) => (b.ts || 0) - (a.ts || 0));
    softRender();
  }, (e) => console.warn(e)));
}
function errMsg(e) {
  const m = {
    "auth/invalid-credential": "E-mail ou senha incorretos.",
    "auth/wrong-password": "E-mail ou senha incorretos.",
    "auth/user-not-found": "E-mail ou senha incorretos.",
    "auth/email-already-in-use": "Este e-mail já está cadastrado.",
    "auth/weak-password": "Senha muito curta (mínimo 6 caracteres).",
    "auth/invalid-email": "E-mail inválido.",
    "auth/invalid-action-code": "Link inválido ou já usado. Peça outro.",
    "auth/expired-action-code": "Link expirado. Peça outro.",
    "auth/unauthorized-continue-uri": "Domínio não autorizado no Firebase.",
    "auth/operation-not-allowed": "Login por link não está ativado no Firebase.",
    "auth/too-many-requests": "Muitas tentativas. Aguarde um pouco.",
    "auth/network-request-failed": "Sem conexão.",
    "permission-denied": "Sem permissão para essa ação."
  };
  return m[e.code] || "Erro: " + (e.code || e.message);
}
