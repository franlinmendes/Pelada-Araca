// Pelada Raiz: desenho da tela.
// Decide qual tela mostrar (login, cadastro, grupos, aguardando aprovação
// ou o app do grupo) e monta o menu lateral.
// ----------------------------------------------------------------------

function softRender() {
  const a = document.activeElement;
  if (document.querySelector(".modal") || a && /INPUT|SELECT|TEXTAREA/.test(a.tagName) && a.type !== "checkbox" && a.type !== "radio") return;
  render();
}
function render() {
  const a = $("#app"), nav = $("#nav");
  $("#who").innerHTML = ME ? esc(ME.nome) + (G && ME.admin ? "<span>Administrador</span>" : "") : "";
  $("#gname").textContent = G ? gNome() : "";
  if (!FB.auth) return;
  if (USER === void 0) {
    a.innerHTML = '<div class="card">Carregando...</div>';
    nav.style.display = "none";
    return;
  }
  if (!USER) {
    nav.style.display = "none";
    $("#mb").style.display = "none";
    a.innerHTML = viewLogin();
    return;
  }
  if (!profLoaded || !mygLoaded || !invLoaded || registering) {
    nav.style.display = "none";
    $("#mb").style.display = "none";
    a.innerHTML = '<div class="card">Carregando...</div>';
    return;
  }
  if (!PROF) {
    nav.style.display = "none";
    $("#mb").style.display = "none";
    a.innerHTML = viewComplete();
    return;
  }
  if (!G) {
    nav.style.display = "none";
    $("#mb").style.display = "none";
    a.innerHTML = viewGrupos();
    return;
  }
  const mm = myMem();
  if (!mm || mm.status !== "aprovado") {
    nav.style.display = "none";
    $("#mb").style.display = "none";
    a.innerHTML = `<div class="card"><h3>${mm && mm.status === "inativo" ? "Acesso indisponível" : mm ? "⏳ Aguardando aprovação" : "Você não está neste grupo"}</h3><p class="m">${mm && mm.status === "inativo" ? "Um administrador negou a sua entrada em " + esc(gNome()) + "." : mm ? "Seu pedido para entrar em " + esc(gNome()) + " foi enviado. Assim que um administrador aprovar, você verá as peladas." : "Você foi removido deste grupo ou saiu dele."}</p>
    <button class="p" onclick="toGroups()">Ver meus grupos</button></div>`;
    return;
  }
  const tabs = [["peladas", "⚽", "Peladas"]];
  if (ME.admin) tabs.push(["jog", "👥", "Jogadores" + (UP.length ? " (" + UP.length + ")" : "")], ["cfg", "⚙️", "Grupo e avisos"], ["prob", "📥", "Problemas" + (PRB.filter((x) => x.status !== "resolvido").length ? " (" + PRB.filter((x) => x.status !== "resolvido").length + ")" : "")]);
  tabs.push(["conv", "✉️", "Convidar"]);
  if (REG || ME.admin) tabs.push(["regras", "📜", "Regras da pelada"]);
  tabs.push(["perfil", "👤", "Perfil"], ["ajuda", "❓", "Ajuda"], ["rep", "🐞", "Relatar Problemas"]);
  nav.style.display = "flex";
  $("#mb").style.display = "";
  nav.innerHTML = `<div class="dh">${avatar(ME, 44)}<div><b style="width:auto;text-align:left">${esc(ME.nome)}</b><small>${esc(gNome())} · ${ME.admin ? "Administrador" : ME.mensalista ? "Mensalista" : "Jogador"}</small></div></div>` + tabs.map((t) => `<button class="${tab === t[0] ? "on" : ""}" onclick="setTab('${t[0]}')"><b>${t[1]}</b>${t[2]}</button>`).join("") + `<button class="sw" onclick="toGroups()"><b>🔁</b>Trocar de grupo</button><button class="out" onclick="toggleMenu(false);FB.AU.signOut(FB.auth)"><b>🚪</b>Sair</button>`;
  if ((tab === "jog" || tab === "cfg" || tab === "prob") && !ME.admin) tab = "peladas";
  if (tab === "regras" && !REG && !ME.admin) tab = "peladas";
  a.innerHTML = tab === "peladas" ? curP ? viewPelada() : viewPeladas() : tab === "jog" ? viewJog() : tab === "cfg" ? viewCfg() : tab === "ajuda" ? viewAjuda() : tab === "rep" ? viewReport() : tab === "regras" ? viewRegras() : tab === "prob" ? viewProblemas() : tab === "conv" ? viewConvite() : viewPerfil();
  applyFilters();
}
function toggleMenu(v) {
  const o = v === void 0 ? !$("#nav").classList.contains("open") : v;
  $("#nav").classList.toggle("open", o);
  $("#ov").classList.toggle("open", o);
}
function editJog(id) {
  editU = id;
  delete PH.e;
  delete PHRM.e;
  render();
  window.scrollTo(0, 0);
}
function setTab(t) {
  toggleMenu(false);
  tab = t;
  FQ = {};
  sentOk = false;
  closeP();
  editU = null;
  delete PH.p;
  delete PHRM.p;
  showNew = false;
  render();
  window.scrollTo(0, 0);
}
