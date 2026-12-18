// Pelada Raiz: tela "Meus grupos".
// Criar grupo, entrar pelo link ou código de convite, confirmar o e-mail,
// aceitar ou recusar convite por e-mail e sair do grupo.
// ----------------------------------------------------------------------

const LOGO_CARD = () => `<div style="text-align:center;margin:8px 0 12px"><img src="logo-256.png" alt="Pelada Raiz" class="logo-big"></div>`;
const perfilBase = () => {
  const o = { nome: PROF.nome || "", nascimento: PROF.nascimento || "", pos: PROF.pos || "", email: (USER.email || "").toLowerCase() };
  if (PROF.foto) o.foto = PROF.foto;
  return o;
};
const appUrl = () => location.origin + location.pathname;
const convLink = () => GR && GR.codigo ? appUrl() + "?g=" + GR.codigo : "";
const convMsg = () => `⚽ Você foi convidado para o grupo ${gNome()} no Pelada Raiz.
Entre pelo link e peça para participar:
${convLink()}`;
const STG = { aprovado: ["", "Entrar"], pendente: ["o", "Aguardando aprovação"], inativo: ["r", "Acesso negado"] };
function viewGrupos() {
  const ms = Object.values(MYG).sort((a, b) => String(a.grupoNome || "").localeCompare(String(b.grupoNome || ""), "pt"));
  let h = `${LOGO_CARD()}<div class="card" style="text-align:center"><h3 style="margin:0 0 4px">Olá, ${esc(String(PROF.nome || "").split(" ")[0])}!</h3><p class="m" style="margin:0">Escolha um grupo, aceite um convite ou crie o seu grupo.</p></div>`;
  if (INV.length && !USER.emailVerified) h += `<div class="card"><h3>✉️ Convites para você (${INV.length})</h3><p class="m">Para aceitar, confirme que o e-mail ${esc(USER.email)} é seu: toque em <b>Enviar confirmação</b>, abra o link que chegar no e-mail e depois toque em <b>Já confirmei</b>.</p>
    <div class="row"><button class="s" onclick="sendVerify()">Enviar confirmação</button><button class="s on" onclick="checkVerify()">Já confirmei</button></div>` + INV.map((c) => `<div class="m" style="border-top:1px solid #8883;padding:6px 0">${esc(c.grupoNome || "Grupo")} · convite de ${esc(c.por || "um administrador")}</div>`).join("") + "</div>";
  else if (INV.length) h += `<div class="card"><h3>✉️ Convites para você (${INV.length})</h3>` + INV.map((c) => `<div class="pl" style="padding:8px 0;border-top:1px solid #8883"><div class="i"><b>${esc(c.grupoNome || "Grupo")}</b><br><small>Convite de ${esc(c.por || "um administrador")}</small></div>
    <button class="s on" onclick="acceptInv('${jsa(c.gid)}')">Aceitar</button><button class="d" onclick="declineInv('${jsa(c.gid)}')">Recusar</button></div>`).join("") + "</div>";
  h += `<div class="card"><h3>Meus grupos</h3>` + (ms.length ? ms.map((m) => {
    const t = STG[m.status] || STG.pendente;
    return m.status === "aprovado" ? `<button class="gl" onclick="selectGroup('${jsa(m.gid)}')"><span class="i"><b>${esc(m.grupoNome || "Grupo")}</b><small class="m">${m.admin ? "Administrador" : m.mensalista ? "Mensalista" : "Jogador"}</small></span><span aria-hidden="true">›</span></button>` : `<div class="gl"><span class="i"><b>${esc(m.grupoNome || "Grupo")}</b></span><span class="tag ${t[0]}">${t[1]}</span></div>`;
  }).join("") : '<p class="m">Você ainda não participa de nenhum grupo.</p>') + "</div>";
  h += `<div class="card"><h3>🔗 Entrar com um convite</h3><p class="m">Cole o link de convite que recebeu (ou só o código). Um administrador do grupo precisa aprovar a sua entrada.</p>
  <input id="j_c" placeholder="Link ou código do convite" autocomplete="off"><button class="p" onclick="joinByCode()">Pedir para entrar</button></div>`;
  h += `<div class="card"><h3>➕ Criar um grupo</h3><p class="m">Você será o administrador. O grupo começa sem peladas e sem regras; depois é só convidar a turma.</p>
  <label for="g_n">Nome do grupo</label><input id="g_n" maxlength="60" placeholder="Ex.: Pelada de quinta"><button class="p" onclick="createGroup()">Criar grupo</button></div>`;
  return h + `<button class="d" style="width:100%" onclick="FB.AU.signOut(FB.auth)">Sair da conta</button>`;
}
function newCode() {
  const A = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  let c = "";
  const r = crypto.getRandomValues(new Uint32Array(8));
  for (const x of r) c += A[x % A.length];
  return c;
}
async function setCodigo(gid, nome, old) {
  const { F, db } = FB, c = newCode();
  await F.setDoc(F.doc(db, "codigos", c), { gid, nome, ts: Date.now() });
  await F.updateDoc(F.doc(db, "grupos", gid), { codigo: c });
  // Se o código antigo não for apagado, o link antigo continuaria valendo: o erro sobe para o admin ver.
  if (old) await F.deleteDoc(F.doc(db, "codigos", old));
  return c;
}
async function createGroup() {
  const nome = $("#g_n").value.trim();
  if (nome.length < 2 || nome.length > 60) return alert("O nome do grupo deve ter de 2 a 60 caracteres.");
  const { F, db } = FB, ref = F.doc(F.collection(db, "grupos")), gid = ref.id, now = Date.now();
  try {
    const b = F.writeBatch(db);
    b.set(ref, { nome, criadoPor: USER.uid, criadoEm: now, vagasPadrao: 20, localPadrao: "" });
    b.set(F.doc(db, "grupos", gid, "membros", USER.uid), { ...perfilBase(), uid: USER.uid, gid, grupoNome: nome, status: "aprovado", admin: true, mensalista: false, criadoEm: now });
    await b.commit();
    await setCodigo(gid, nome, null);
    selectGroup(gid);
  } catch (e) {
    alert(errMsg(e));
  }
}
async function joinByCode(raw, auto) {
  let c = String(raw || ($("#j_c") || {}).value || "").trim();
  const m = c.match(/[?&]g=([A-Za-z0-9]+)/);
  if (m) c = m[1];
  c = c.replace(/[^A-Za-z0-9]/g, "").toUpperCase();
  if (!c) {
    if (!auto) alert("Cole o link de convite ou digite o código.");
    return;
  }
  const { F, db } = FB;
  try {
    const s = await F.getDoc(F.doc(db, "codigos", c));
    if (!s.exists()) return alert("Este convite não vale mais. Peça um link novo a um administrador do grupo.");
    const { gid, nome } = s.data(), cur = MYG[gid];
    if (cur) {
      if (cur.status === "aprovado") {
        selectGroup(gid);
        return;
      }
      return alert(cur.status === "pendente" ? "Seu pedido para entrar em " + nome + " já foi enviado. Aguarde a aprovação de um administrador." : "Sua entrada em " + nome + " foi negada por um administrador do grupo.");
    }
    await F.setDoc(F.doc(db, "grupos", gid, "membros", USER.uid), { ...perfilBase(), uid: USER.uid, gid, grupoNome: nome, status: "pendente", admin: false, mensalista: false, codigo: c, criadoEm: Date.now() });
    const i = $("#j_c");
    if (i) i.value = "";
    alert("Pedido enviado para " + nome + ". Um administrador do grupo precisa aprovar a sua entrada.");
  } catch (e) {
    alert(errMsg(e));
  }
}
async function sendVerify() {
  try {
    await FB.AU.sendEmailVerification(USER, { url: appUrl() });
    alert("Enviamos um link de confirmação para " + USER.email + ". Abra o e-mail, toque no link e volte aqui.");
  } catch (e) {
    alert(errMsg(e));
  }
}
async function checkVerify() {
  try {
    await USER.reload();
    await USER.getIdToken(true);
  } catch (e) {
  }
  if (USER.emailVerified) render();
  else alert("Ainda não recebemos a confirmação. Abra o link do e-mail e tente de novo.");
}
async function acceptInv(gid) {
  const inv = INV.find((i) => i.gid === gid);
  if (!inv) return;
  const { F, db } = FB, ref = F.doc(db, "grupos", gid, "membros", USER.uid), cur = MYG[gid];
  try {
    if (cur) {
      if (cur.status !== "aprovado") await F.updateDoc(ref, { status: "aprovado", grupoNome: inv.grupoNome || cur.grupoNome || "" });
    } else await F.setDoc(ref, { ...perfilBase(), uid: USER.uid, gid, grupoNome: inv.grupoNome || "", status: "aprovado", admin: false, mensalista: false, criadoEm: Date.now() });
    await F.deleteDoc(F.doc(db, "grupos", gid, "convites", inv.email || inv.id));
    selectGroup(gid);
  } catch (e) {
    alert(errMsg(e));
  }
}
async function declineInv(gid) {
  const inv = INV.find((i) => i.gid === gid);
  if (!inv || !confirm("Recusar o convite para " + (inv.grupoNome || "este grupo") + "?")) return;
  try {
    await FB.F.deleteDoc(FB.F.doc(FB.db, "grupos", gid, "convites", inv.email || inv.id));
  } catch (e) {
    alert(errMsg(e));
  }
}
async function leaveGroup() {
  if (!confirm("Sair do grupo " + gNome() + "?\n\nVocê continua com a sua conta no app. Para voltar, precisa de um novo convite.")) return;
  const { F, db } = FB;
  try {
    // Libera a vaga nas peladas abertas marcando "fora" (mantém a punição, se houver).
    await Promise.all(PL.filter((p) => p.status === "aberta").map(async (p) => {
      const ref = F.doc(db, ...gp(), "peladas", p.id, "rsvps", USER.uid), r = await F.getDoc(ref);
      if (r.exists() && r.data().intent === "dentro") {
        const d = { intent: "fora", ts: Date.now(), by: USER.uid };
        if (r.data().espera) d.espera = true;
        await F.setDoc(ref, d);
      }
    }));
    await F.deleteDoc(F.doc(db, ...gp(), "membros", USER.uid));
    toGroups();
  } catch (e) {
    alert(errMsg(e));
  }
}
