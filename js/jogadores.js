// Pelada Raiz: aba Jogadores (admin).
// Aprovar pedidos, cadastrar, editar e remover jogadores do grupo.
// ----------------------------------------------------------------------

function viewJog() {
  if (editU !== null) return formJog();
  const us = Object.values(U).sort(byNome);
  let h = "";
  if (UP.length) h += `<div class="card"><h3>⏳ Aguardando aprovação (${UP.length})</h3><p class="m">Pedidos feitos pelo link de convite. Só depois de aprovado o jogador vê as peladas do grupo. Se negar, ele fica inativo neste grupo.</p>` + UP.slice().sort(byNome).map((u) => `<div class="pl" style="padding:6px 0;border-top:1px solid #8883">${avatar(u, 40)}<div class="i"><b>${esc(u.nome)}</b> <span class="tag gr">${POSN[u.pos] || "?"}</span><br><small>${esc(u.email)} · ${ageOf(u)} anos</small></div>
    <button class="s on" onclick="setAcesso('${jsa(u.id)}','aprovado')">Aprovar</button><button class="d" onclick="setAcesso('${jsa(u.id)}','inativo')">Negar</button></div>`).join("") + "</div>";
  h += `<button class="p" style="margin:0 0 10px" onclick="editJog('new')">+ Cadastrar jogador (${us.length}/${MAXU})</button>` + FIL("jog") + us.map((u) => {
    const r = R[u.id];
    return `<div class="card pl" ${FR("jog", u.nome)}>${avatar(u, 40)}<div class="i"><b>${esc(u.nome)}</b> <span class="tag gr">${POSN[u.pos] || "?"}</span>${u.mensalista ? '<span class="tag b">Mensalista</span>' : ""}${u.admin ? '<span class="tag o">Admin</span>' : ""}<br>
  <small>${esc(u.email)} · ${ageOf(u)} anos · ${r ? `nota ${r.nota} · res. ${r.vel}` : '<span style="color:var(--r)">sem nota</span>'}</small></div>
  <button class="s" onclick="editJog('${jsa(u.id)}')">Editar</button></div>`;
  }).join("");
  if (UI.length) h += `<details class="card"><summary>Inativos (${UI.length})</summary>` + UI.slice().sort(byNome).map((u) => `<div class="pl" style="padding:6px 0;border-top:1px solid #8883"><div class="i">${esc(u.nome)}<br><small>${esc(u.email)}</small></div><button class="s" onclick="setAcesso('${jsa(u.id)}','aprovado')">Reativar</button></div>`).join("") + "</details>";
  h += `<p class="m" style="text-align:center">Para trazer alguém que já tem conta no app, use <a href="#" onclick="setTab('conv');return false">Convidar</a>.</p>`;
  return h;
}
async function setAcesso(id, status) {
  if (status === "inativo" && !confirm("Negar a entrada? O jogador ficará inativo e não aparecerá mais no sistema.")) return;
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "membros", id), { status });
  } catch (e) {
    alert(errMsg(e));
  }
}
function opts(v) {
  return Array.from({ length: 10 }, (_, i) => `<option ${i + 1 == v ? "selected" : ""}>${i + 1}</option>`).join("");
}
function formJog() {
  const isNew = editU === "new", u = isNew ? { nome: "", email: "", nascimento: "", pos: "meia", mensalista: false, admin: false } : U[editU];
  if (!u) {
    editU = null;
    return viewJog();
  }
  const r = R[u.id] || { nota: 5, vel: 5 };
  return `<div class="card"><h3>${isNew ? "Cadastrar jogador" : "Editar jogador"}</h3>
  ${photoField("e", u)}
  <label>Nome</label><input id="e_n" value="${esc(u.nome)}">
  <label>E-mail</label><input id="e_e" type="email" value="${esc(u.email)}" ${isNew ? "" : "disabled"}>
  ${isNew ? '<label>Senha inicial (mín. 6 caracteres)</label><input id="e_pw" value="123456"><p class="m">Passe essa senha ao jogador. Se ele esquecer, use "Esqueci minha senha" na tela de login.</p>' : ""}
  <div class="row"><div><label>Data de nascimento</label>${DATEIN("e_i", u.nascimento)}</div>
  <div><label>Posição</label><select id="e_pos">${posOpts(u.pos)}</select></div></div>
  <div class="row"><div><label>Nota (1-10)</label><select id="e_no">${opts(r.nota)}</select></div>
  <div><label>Velocidade/resistência (1-10)</label><select id="e_v">${opts(r.vel)}</select></div></div>
  <label class="chk"><input type="checkbox" id="e_m" ${u.mensalista ? "checked" : ""}> Mensalista</label>
  <label class="chk"><input type="checkbox" id="e_a" ${u.admin ? "checked" : ""} ${u.id === ME.id ? "disabled" : ""}> Administrador</label>
  <button class="p" onclick="saveU()">Salvar</button>
  <div class="row" style="margin-top:8px"><button class="s" onclick="editJog(null)">Cancelar</button>${!isNew && u.id !== ME.id ? `<button class="d" onclick="delU()">Remover do grupo</button>` : ""}</div></div>`;
}
async function saveU() {
  const o = readProfile("e"), isNew = editU === "new";
  if (!validProfile(o)) return;
  const mensalista = $("#e_m").checked, admin = $("#e_a").checked, nota = +$("#e_no").value, vel = +$("#e_v").value, { F, db } = FB;
  try {
    let uid = editU, email;
    if (isNew) {
      if (Object.keys(U).length >= MAXU) return alert("Limite de " + MAXU + " jogadores por grupo.");
      email = $("#e_e").value.trim();
      if (!email) return alert("Informe o e-mail.");
      const tmp = $("#e_pw").value;
      if (tmp.length < 6) return alert("Senha inicial: mínimo 6 caracteres.");
      const sec = FB.A0.initializeApp(window.FIREBASE_CONFIG, "sec" + Date.now()), a2 = FB.AU.getAuth(sec);
      uid = (await FB.AU.createUserWithEmailAndPassword(a2, email, tmp)).user.uid;
      {
        const p0 = { ...o };
        if (p0.foto && typeof p0.foto !== "string") delete p0.foto;
        await F.setDoc(F.doc(F.getFirestore(sec), "users", uid), { ...p0, email: email.toLowerCase(), createdAt: Date.now() });
      }
      await FB.AU.signOut(a2);
      await FB.A0.deleteApp(sec);
      // O cadastro no app é gravado pela própria conta nova (antes de sair dela); o vínculo com o grupo, pelo admin.
      await F.setDoc(F.doc(db, ...gp(), "membros", uid), { ...o, email: email.toLowerCase(), uid, gid: G, grupoNome: gNome(), mensalista, admin, status: "aprovado", criadoEm: Date.now() });
    } else await F.updateDoc(F.doc(db, ...gp(), "membros", uid), { ...o, mensalista, admin: uid === ME.id ? true : admin });
    await F.setDoc(F.doc(db, ...gp(), "ratings", uid), { nota, vel });
    editJog(null);
  } catch (e) {
    alert(errMsg(e));
  }
}
async function delU() {
  const u = U[editU] || {};
  if (!confirm("Remover " + (u.nome || "este jogador") + " do grupo " + gNome() + "?\n\nEle continua cadastrado no app e nos outros grupos, mas perde as notas deste grupo. As vagas dele em peladas abertas são liberadas.")) return;
  const { F, db } = FB, id = editU;
  try {
    await Promise.all(PL.filter((p) => p.status === "aberta").map((p) => F.deleteDoc(F.doc(db, ...gp(), "peladas", p.id, "rsvps", id)).catch(() => {
    })));
    await F.deleteDoc(F.doc(db, ...gp(), "ratings", id)).catch(() => {
    });
    await F.deleteDoc(F.doc(db, ...gp(), "membros", id));
    editJog(null);
  } catch (e) {
    alert(errMsg(e));
  }
}
