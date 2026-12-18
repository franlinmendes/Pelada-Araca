// Pelada Raiz: login e cadastro no app.
// ----------------------------------------------------------------------

function posOpts(v) {
  return Object.entries(POSN).map(([k, n]) => `<option value="${k}" ${k === v ? "selected" : ""}>${n}</option>`).join("");
}
function viewLogin() {
  if (mode === "signup") return `${LOGO_CARD()}<div class="card"><h3>Criar conta</h3>
  ${photoField("s")}
  <label>Nome</label><input id="s_n" autocomplete="name">
  <label>E-mail (será seu login)</label><input id="s_e" type="email" autocomplete="email">
  <label>Senha (mín. 6 caracteres)</label><input id="s_p" type="password" autocomplete="new-password">
  <div class="row"><div><label>Data de nascimento</label>${DATEIN("s_i")}</div>
  <div><label>Posição</label><select id="s_pos"><option value="">Escolha</option>${posOpts("")}</select></div></div>
  <button class="p" onclick="doSignup()">Cadastrar</button>
  <button class="s" style="width:100%;margin-top:8px" onclick="mode='login';render()">Já tenho conta</button></div>`;
  let inv = null;
  try {
    inv = localStorage.getItem("pr-convite");
  } catch (e) {
  }
  return `${LOGO_CARD()}${inv ? '<div class="card m">✉️ Você recebeu um convite para um grupo. Entre ou crie sua conta: o pedido de entrada é enviado em seguida.</div>' : ""}<div class="card"><h3>Entrar</h3>
  <label>E-mail</label><input id="l_e" type="email" autocomplete="email">
  <label>Senha</label><input id="l_p" type="password" autocomplete="current-password">
  <button class="p" onclick="doLogin()">Entrar</button>
  <button class="s" style="width:100%;margin-top:8px" onclick="sendLink()">Entrar por link no e-mail (sem senha)</button>
  <button class="s" style="width:100%;margin-top:8px" onclick="mode='signup';render()">Criar conta</button>
  <p class="m" style="text-align:center"><a href="#" onclick="doReset();return false">Esqueci minha senha</a></p></div>`;
}
async function doLogin() {
  try {
    await FB.AU.signInWithEmailAndPassword(FB.auth, $("#l_e").value.trim(), $("#l_p").value);
  } catch (e) {
    alert(errMsg(e));
  }
}
async function sendLink() {
  const e = $("#l_e").value.trim();
  if (!e) return alert("Digite seu e-mail acima.");
  try {
    await FB.AU.sendSignInLinkToEmail(FB.auth, e, { url: location.origin + location.pathname, handleCodeInApp: true });
    localStorage.setItem("pr-email", e);
    alert("Enviamos um link para o seu e-mail (veja também o spam). Toque nele para entrar.\nNo iPhone, o link abre no Safari.");
  } catch (x) {
    alert(errMsg(x));
  }
}
async function finishLink() {
  let e = localStorage.getItem("pr-email") || localStorage.getItem("araca-email");
  if (!e) e = prompt("Confirme o e-mail para concluir o login:");
  if (!e) return;
  try {
    await FB.AU.signInWithEmailLink(FB.auth, e.trim(), location.href);
    localStorage.removeItem("pr-email");
    localStorage.removeItem("araca-email");
  } catch (x) {
    alert(errMsg(x));
  }
  history.replaceState(null, "", location.pathname);
}
async function doReset() {
  const e = $("#l_e").value.trim();
  if (!e) return alert("Digite seu e-mail acima.");
  try {
    await FB.AU.sendPasswordResetEmail(FB.auth, e);
    alert("Enviamos um e-mail para redefinir a senha (veja também o spam).");
  } catch (x) {
    alert(errMsg(x));
  }
}
function readProfile(p) {
  const nome = $("#" + p + "_n") ? $("#" + p + "_n").value.trim() : "";
  const nascimento = isoOk($("#" + p + "_i").value), pos = $("#" + p + "_pos").value;
  const o = { nome, nascimento, pos };
  if (PH[p]) o.foto = PH[p];
  else if (PHRM[p]) o.foto = FB.F.deleteField();
  return o;
}
function validProfile(o, needNome = true) {
  if (needNome && !o.nome) {
    alert("Informe o nome.");
    return false;
  }
  const a = o.nascimento ? ageOf({ nascimento: o.nascimento }) : 0;
  if (!(a >= 10 && a <= 90)) {
    alert("Escolha uma data de nascimento válida (idade entre 10 e 90 anos).");
    return false;
  }
  if (!POSN[o.pos]) {
    alert("Escolha a posição.");
    return false;
  }
  return true;
}
async function doSignup() {
  const o = readProfile("s"), email = $("#s_e").value.trim(), senha = $("#s_p").value;
  if (!email) return alert("Informe o e-mail.");
  if (senha.length < 6) return alert("Senha muito curta (mínimo 6 caracteres).");
  if (!validProfile(o)) return;
  registering = true;
  try {
    const c = await FB.AU.createUserWithEmailAndPassword(FB.auth, email, senha);
    await FB.F.setDoc(FB.F.doc(FB.db, "users", c.user.uid), { ...o, email: email.toLowerCase(), createdAt: Date.now() });
  } catch (e) {
    alert(errMsg(e));
  }
  registering = false;
  render();
}
function viewComplete() {
  return `<div class="card"><h3>Complete seu cadastro</h3>${photoField("c")}<p class="m">${esc(USER.email)}</p>
  <label>Nome</label><input id="c_n"><div class="row"><div><label>Data de nascimento</label>${DATEIN("c_i")}</div>
  <div><label>Posição</label><select id="c_pos"><option value="">Escolha</option>${posOpts("")}</select></div></div>
  <button class="p" onclick="doComplete()">Salvar</button>
  <button class="s" style="width:100%;margin-top:8px" onclick="FB.AU.signOut(FB.auth)">Sair</button></div>`;
}
async function doComplete() {
  const o = readProfile("c");
  if (!validProfile(o)) return;
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, "users", USER.uid), { ...o, email: (USER.email || "").toLowerCase(), createdAt: Date.now() });
  } catch (e) {
    alert(errMsg(e));
  }
}
