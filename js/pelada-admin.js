// Pelada Raiz: ações do admin dentro da pelada.
// Presença e punição, vagas, visitantes, sorteio, status, local, exclusão
// e avisos pelo WhatsApp/SMS.
// ----------------------------------------------------------------------

function viewAdminP(p, L) {
  const us = Object.values(U).sort(byNome);
  let h = `<div class="card"><h3>🔧 Administrar</h3>
  <label>Local da pelada</label><input id="l_loc" value="${esc(p.local || "")}" placeholder="Link do Waze/Google Maps ou endereço" autocomplete="off">
  <button class="s" style="width:100%;margin-bottom:10px" onclick="saveLocal()">Salvar local</button>`;
  if (p.status === "aberta") h += `<label>Número máximo de jogadores (vagas)</label><input id="l_max" type="number" inputmode="numeric" min="2" max="${MAXV}" value="${p.max}">
  <button class="s" style="width:100%;margin-bottom:10px" onclick="saveMax()">Salvar vagas</button>`;
  if (p.status === "aberta") h += `<button class="p" onclick="askTeams()">🎲 Sortear times (${lists(p, Date.now(), true).dentro.length} jogadores)</button>`;
  if (p.status === "sorteada") h += `<button class="p" onclick="askTeams()">🔀 Sortear de novo</button>
    <button class="p" onclick="setStatus('finalizada')">🏁 Finalizar pelada</button>
    <button class="s" style="width:100%;margin-top:8px" onclick="setStatus('aberta',true)">Cancelar sorteio (reabrir)</button>`;
  h += `<button class="s" style="width:100%;margin-top:8px" onclick="notify()">📲 Avisar contatos</button>
  <button class="d" style="width:100%;margin-top:8px" onclick="delPelada()">Excluir pelada</button></div>`;
  if (p.status === "aberta") h += viewVis(p);
  return h;
}
function viewVis(p) {
  const vs = p.visitantes || [];
  return `<div class="card"><h3>🧑‍🤝‍🧑 Visitantes</h3><p class="m">Valem só para esta pelada e não ficam cadastrados. Entram direto na lista de dentro.</p>
  ${vs.map((v) => `<div class="pl" style="padding:5px 0;border-top:1px solid #8883"><div class="i">${esc(v.nome)} <small>${POSN[v.pos] || ""} · ${v.idade} anos · nota ${(VN[v.id] || {}).nota ?? "?"} · res. ${(VN[v.id] || {}).vel ?? "?"}</small></div><button class="d" onclick="delVis('${jsa(v.id)}')">✕</button></div>`).join("")}
  <div class="row" style="margin-top:8px"><div><label>Idade</label><input id="v_i" type="number" inputmode="numeric" min="5" max="90"></div>
  <div><label>Posição</label><select id="v_pos">${posOpts("meia")}</select></div></div>
  <div class="row"><div><label>Nota (1-10)</label><select id="v_no">${opts(5)}</select></div><div><label>Velocidade/resistência</label><select id="v_v">${opts(5)}</select></div></div>
  <button class="p" onclick="addVis()">+ Adicionar visitante</button></div>`;
}
async function addVis() {
  const p = curPel(), vs = p.visitantes || [], idade = parseInt($("#v_i").value);
  if (!(idade >= 5 && idade <= 90)) return alert("Informe a idade (5 a 90).");
  const n = vs.reduce((m, v2) => Math.max(m, parseInt(String(v2.nome).replace(/\D/g, "")) || 0), 0) + 1, id = "v" + Date.now().toString(36);
  const v = { id, nome: "Visitante " + n, idade, pos: $("#v_pos").value };
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP, "vnotas", id), { nota: +$("#v_no").value, vel: +$("#v_v").value });
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP), { visitantes: [...vs, v] });
    $("#v_i").value = "";
  } catch (e) {
    alert(errMsg(e));
  }
}
async function delVis(id) {
  const p = curPel();
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP), { visitantes: (p.visitantes || []).filter((v) => v.id !== id) });
    await FB.F.deleteDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP, "vnotas", id));
  } catch (e) {
    alert(errMsg(e));
  }
}
function askTeams() {
  const p = curPel(), n = lists(p, Date.now(), true).dentro.length;
  if (n < 2) return alert("É preciso pelo menos 2 jogadores dentro.");
  const d = document.createElement("div");
  d.className = "modal";
  d.innerHTML = `<div class="card"><h3>Dividir ${n} jogadores</h3><label>Em quantos times?</label>
  <input id="nt" type="number" min="2" max="${n}" value="2" inputmode="numeric">
  <div class="row"><button class="s" id="cx">Cancelar</button><button class="p" id="ok" style="margin:0">Sortear</button></div></div>`;
  document.body.appendChild(d);
  $("#cx").onclick = () => {
    d.remove();
    render();
  };
  $("#ok").onclick = async () => {
    const k = parseInt($("#nt").value);
    if (!(k >= 2 && k <= n)) return alert("Número de times inválido (2 a " + n + ").");
    d.remove();
    await sortear(k);
  };
}
async function sortear(k) {
  const p = curPel(), pl = lists(p, Date.now(), true).dentro.map((u) => ({ id: u.id, nome: u.nome, pos: u.pos, idade: ageOf(u), nota: rate(u.id).nota || 5, vel: rate(u.id).vel || 5 }));
  // Sortear de novo com o mesmo número de times: nunca repete a divisão atual.
  const teams = Balance.balance(pl, k, p.status === "sorteada" && p.times ? p.times.map((t) => t.jogadores.map((j) => j.id)) : null);
  const times = teams.map((t) => ({ jogadores: t.map((x) => ({ id: x.id, nome: x.nome, pos: x.pos })) }));
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP), { status: "sorteada", times, sorteadoEm: Date.now() });
  } catch (e) {
    alert(errMsg(e));
  }
  render();
  window.scrollTo(0, 0);
}
async function setStatus(s, clear) {
  if (s === "finalizada" && !confirm("Finalizar a pelada?")) return;
  const upd = { status: s }, p = curPel();
  if (clear) upd.times = FB.F.deleteField();
  if (s === "finalizada") {
    const now = Date.now();
    upd.finalizadaEm = now;
    upd.votacaoAte = now + PRAZO;
    upd.participantes = [...new Set((p.times || []).flatMap((t) => t.jogadores.map((j) => j.id)))];
  }
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP), upd);
  } catch (e) {
    alert(errMsg(e));
  }
}
async function saveMax() {
  const p = curPel(), v = $("#l_max").value.trim(), n = /^\d+$/.test(v) ? +v : NaN, nv = (p.visitantes || []).length;
  if (!(n >= 2 && n <= MAXV)) return alert("Número de vagas inválido (de 2 a " + MAXV + ").");
  if (n < nv) return alert("Há " + nv + " visitante(s) nesta pelada. As vagas não podem ser menos que isso.");
  if (n === p.max) return alert("As vagas já são " + n + ".");
  const a = lists(p).dentro.filter((u) => !u.visitante).map((u) => u.id), b = lists({ ...p, max: n }).dentro.filter((u) => !u.visitante).map((u) => u.id);
  const desce = a.filter((id) => !b.includes(id)).map((id) => U[id].nome), sobe = b.filter((id) => !a.includes(id)).map((id) => U[id].nome);
  let msg = "Mudar as vagas de " + p.max + " para " + n + "?";
  if (desce.length) msg += "\n\nVão para a lista de espera: " + desce.join(", ");
  if (sobe.length) msg += "\n\nSobem da espera: " + sobe.join(", ");
  if (!confirm(msg)) return;
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP), { max: n });
  } catch (e) {
    alert(errMsg(e));
  }
}
async function saveLocal() {
  const loc = normLocal($("#l_loc").value);
  if (!loc.ok) return alert("Link inválido. Use um link do Waze ou do Google Maps, ou digite o endereço.");
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP), { local: loc.v });
    alert("Local salvo.");
  } catch (e) {
    alert(errMsg(e));
  }
}
async function delPelada() {
  if (!confirm("Excluir esta pelada?")) return;
  try {
    await FB.F.deleteDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP));
    closeP();
    render();
  } catch (e) {
    alert(errMsg(e));
  }
}
function pelText() {
  const p = curPel(), url = location.origin + location.pathname;
  if (p.status === "finalizada" && p.votacaoAte && Date.now() < p.votacaoAte) return `🗳 Votação de notas aberta: ${p.titulo}
Quem jogou pode avaliar os outros jogadores até ${fms(p.votacaoAte)}.

${url}`;
  if (p.times) return "⚽ " + p.titulo + "\n\n" + p.times.map((t, i) => `*Time ${i + 1}*
` + t.jogadores.slice().sort(byNome).map((j) => `- ${j.nome} (${POSN[j.pos]})`).join("\n")).join("\n\n");
  return `⚽ ${p.titulo}
${fdate(p.data)} · ${p.max} vagas${p.local ? "\n📍 " + (/^https?:\/\//i.test(p.local) ? p.local : p.local + " " + localUrl(p.local)) : ""}

Confirme sua presença: ${url}`;
}
function notify() {
  if (!CT.length && !GRP) return alert("Cadastre o link do grupo do WhatsApp ou números na aba Grupo e avisos.");
  const d = document.createElement("div");
  d.className = "modal";
  d.innerHTML = `<div class="card"><h3>Avisar contatos</h3>${GRP ? `<p class="m">Grupo: o app copia a mensagem e abre o grupo; é só colar e enviar.</p>
  <button class="p" style="margin:0 0 8px" onclick="sendGroup()">💬 Enviar para o grupo</button>
  ${navigator.share ? '<button class="s" style="width:100%;margin-bottom:12px" onclick="shareMsg()">Compartilhar (escolher o grupo no WhatsApp)</button>' : ""}` : ""}
  ${CT.length ? '<p class="m">Contatos individuais: abre o WhatsApp (ou SMS) com a mensagem pronta.</p>' : ""}
  ${CT.map((c, i) => `<div class="pl" style="margin:6px 0"><div class="i">${esc(c.nome || c.tel)}<br><small>${esc(c.tel)}</small></div>
  <button class="s" onclick="wa(${i})">WhatsApp</button><button class="s" onclick="sms(${i})">SMS</button></div>`).join("")}
  <button class="p" onclick="this.closest('.modal').remove();render()">Fechar</button></div>`;
  document.body.appendChild(d);
}
async function sendGroup() {
  try {
    await navigator.clipboard.writeText(pelText());
  } catch (e) {
    return alert('Não consegui copiar. Use "Compartilhar".');
  }
  alert("Mensagem copiada! No grupo, cole e envie.");
  location.href = GRP;
}
function shareMsg() {
  navigator.share({ text: pelText() }).catch(() => {
  });
}
function wa(i) {
  location.href = "https://wa.me/" + digits(CT[i].tel) + "?text=" + encodeURIComponent(pelText());
}
function sms(i) {
  location.href = "sms:" + digits(CT[i].tel) + "?&body=" + encodeURIComponent(pelText());
}
