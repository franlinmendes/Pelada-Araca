// Pelada Raiz: perfil do usuário (vale para todos os grupos).
// ----------------------------------------------------------------------

function viewPerfil() {
  return `<div class="card"><h3>Meu perfil</h3>${photoField("p", ME)}<p class="m">${esc(ME.email)}${ME.mensalista ? ' · <span class="tag b">Mensalista</span>' : ""}${ME.admin ? ' <span class="tag o">Admin</span>' : ""}</p>
  <label>Nome</label><input id="p_n" value="${esc(ME.nome)}">
  <div class="row"><div><label>Data de nascimento</label>${DATEIN("p_i", ME.nascimento)}</div>
  <div><label>Posição</label><select id="p_pos">${posOpts(ME.pos)}</select></div></div>
  <button class="p" onclick="saveProfile()">Salvar</button>
  <p class="m">Nome, data, posição e foto valem para todos os seus grupos.</p></div>
  ${!ME.admin ? `<button class="s" style="width:100%;margin-bottom:10px" onclick="leaveGroup()">Sair do grupo ${esc(gNome())}</button>` : ""}
  <button class="d" style="width:100%" onclick="FB.AU.signOut(FB.auth)">Sair da conta</button>`;
}
async function saveProfile() {
  const o = readProfile("p");
  if (!validProfile(o)) return;
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, "users", USER.uid), o);
    // Leva o perfil para o cadastro em cada grupo (o admin vê esses dados).
    await Promise.all(Object.keys(MYG).map((gid) => FB.F.updateDoc(FB.F.doc(FB.db, "grupos", gid, "membros", USER.uid), o).catch((e) => console.warn(e))));
    alert("Salvo!");
  } catch (e) {
    alert(errMsg(e));
  }
}
