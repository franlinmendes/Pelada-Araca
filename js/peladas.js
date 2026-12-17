// Pelada Raiz: peladas.
// Lista e criação de peladas, cálculo de vagas e lista de espera (lists),
// tela da pelada com a lista única, copiar lista e times sorteados.
// ----------------------------------------------------------------------

const STATUS = { aberta: ["Aberta", ""], sorteada: ["Times sorteados", "b"], finalizada: ["Finalizada", "gr"] };
function viewPeladas() {
  let h = "";
  if (isAdm()) {
    h += showNew ? `<div class="card"><h3>Nova pelada</h3>
    <label>Título</label><input id="n_t" value="${esc(gNome())}">
    <div class="row"><div><label>Data</label>${DATEIN("n_d", "", "pel")}</div>
    <div><label>Hora</label>${TIMEIN("n_h")}</div></div>
    <label>Local (opcional)</label><input id="n_l" value="${esc(GR && GR.localPadrao || "")}" placeholder="Cole o link do Waze/Google Maps ou digite o endereço" autocomplete="off">
    <label>Número máximo de jogadores</label><input id="n_m" type="number" inputmode="numeric" value="${GR && GR.vagasPadrao || 20}" min="2" max="100">
    <label>Já confirmados (opcional): quem for marcado entra dentro; quem confirmar depois segue a fila</label>${FIL("cr")}
    <div style="max-height:260px;overflow:auto;margin-bottom:8px">${Object.values(U).sort(byNome).map((u) => `<label class="chk" ${FR("cr", u.nome)}><input type="checkbox" ${NEWSEL.has(u.id) ? "checked" : ""} onchange="this.checked?NEWSEL.add('${jsa(u.id)}'):NEWSEL.delete('${jsa(u.id)}')"> ${esc(u.nome)}</label>`).join("")}</div>
    <button class="p" onclick="createPelada()">Criar pelada</button>
    <button class="s" style="width:100%;margin-top:8px" onclick="showNew=false;render()">Cancelar</button></div>` : `<button class="p" style="margin:0 0 10px" onclick="NEWSEL=new Set();showNew=true;render()">+ Nova pelada</button>`;
  }
  if (!PL.length) h += '<div class="card m">Nenhuma pelada ainda.</div>';
  return h + PL.map((p) => `<div class="card" onclick="openP('${jsa(p.id)}')" style="cursor:pointer"><div class="pl"><div class="i"><b>${esc(p.titulo)}</b><br><small>${fdate(p.data)} · ${p.max} vagas${p.local ? " · 📍" : ""}</small></div>
  <span class="tag ${STATUS[p.status][1]}">${STATUS[p.status][0]}</span></div></div>`).join("");
}
async function createPelada() {
  const titulo = $("#n_t").value.trim(), dia = isoOk($("#n_d").value), hv = $("#n_h").value.slice(0, 5), hm = /^([01]\d|2[0-3]):([0-5]\d)$/.test(hv) ? hv : "", max = /^\d+$/.test($("#n_m").value.trim()) ? +$("#n_m").value.trim() : NaN;
  if (!titulo) return alert("Informe o título.");
  if (!dia) return alert("Escolha a data no calendário.");
  if (dia < todayISO()) return alert("A data da pelada não pode estar no passado.");
  if (!hm) return alert("Escolha a hora da pelada.");
  {
    const n = new Date(), z = (x) => String(x).padStart(2, "0");
    if (dia + "T" + hm < todayISO() + "T" + z(n.getHours()) + ":" + z(n.getMinutes())) return alert("Esse horário de hoje já passou. Escolha uma hora mais tarde.");
  }
  const loc = normLocal($("#n_l").value);
  if (!loc.ok) return alert("Link inválido. Use um link do Waze ou do Google Maps, ou digite o endereço.");
  const data = dia + "T" + hm;
  if (!(max >= 2 && max <= MAXV)) return alert("Número máximo inválido (de 2 a " + MAXV + ").");
  try {
    const now = Date.now(), ref = await FB.F.addDoc(FB.F.collection(FB.db, ...gp(), "peladas"), { titulo, data, local: loc.v, max, status: "aberta", createdAt: now });
    await Promise.all([...NEWSEL].filter((id) => U[id]).map((id) => FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "peladas", ref.id, "rsvps", id), { intent: "dentro", ts: now, by: ME.id, pre: true })));
    NEWSEL = new Set();
    showNew = false;
    render();
  } catch (e) {
    alert(errMsg(e));
  }
}
function openP(id) {
  FQ = {};
  curP = id;
  RS = {};
  VT = {};
  DC = {};
  VD = {};
  VN = {};
  if (rsUnsub) rsUnsub();
  const { F, db } = FB, subs = [F.onSnapshot(F.collection(db, ...gp(), "peladas", id, "rsvps"), (s) => {
    RS = {};
    s.forEach((d) => RS[d.id] = d.data());
    softRender();
  }, (e) => console.warn(e))];
  if (isAdm()) {
    subs.push(F.onSnapshot(F.collection(db, ...gp(), "peladas", id, "vnotas"), (s) => {
      VN = {};
      s.forEach((d) => VN[d.id] = d.data());
      softRender();
    }, (e) => console.warn(e)));
    subs.push(F.onSnapshot(F.collection(db, ...gp(), "peladas", id, "votos"), (s) => {
      VT = {};
      s.forEach((d) => VT[d.id] = d.data());
      softRender();
    }, (e) => console.warn(e)));
    subs.push(F.onSnapshot(F.collection(db, ...gp(), "peladas", id, "decisoes"), (s) => {
      DC = {};
      s.forEach((d) => DC[d.id] = d.data());
      softRender();
    }, (e) => console.warn(e)));
  } else subs.push(F.onSnapshot(F.doc(db, ...gp(), "peladas", id, "votos", ME.id), (s) => {
    VT = s.exists() ? { [ME.id]: s.data() } : {};
    softRender();
  }, (e) => console.warn(e)));
  rsUnsub = () => subs.forEach((f) => f());
  render();
  window.scrollTo(0, 0);
}
function closeP() {
  curP = null;
  if (rsUnsub) rsUnsub();
  rsUnsub = null;
  RS = {};
  VT = {};
  DC = {};
  VD = {};
  VN = {};
}
const rate = (id) => R[id] || VN[id] || {};
const curPel = () => PL.find((p) => p.id === curP);
// Mensalistas têm 24h (a partir da criação da pelada) para responder; nesse prazo as vagas deles ficam reservadas.
// Depois disso, as vagas livres são de quem chegar primeiro (diaristas inclusive).
const PRAZO = 24 * 36e5;
const deadline = (p) => (p.createdAt || 0) + PRAZO;
const fms = (ms) => {
  const d = new Date(ms), z = (n) => String(n).padStart(2, "0");
  return `${z(d.getDate())}/${z(d.getMonth() + 1)}/${d.getFullYear()} ${z(d.getHours())}:${z(d.getMinutes())}`;
};
// inc=true (usado no sorteio): quem foi mandado para a espera pelo admin entra, na sequência, nas vagas que sobrarem.
function lists(p, now = Date.now(), inc = false) {
  const us = Object.values(U), it = (u) => RS[u.id] && RS[u.id].intent, ts = (u) => RS[u.id].ts || 0, dl = deadline(p), win = now < dl;
  const dentroI = us.filter((u) => it(u) === "dentro");
  const pun = dentroI.filter((u) => RS[u.id].espera);  // mandados para a espera pelo admin
  const prio = dentroI.filter((u) => (u.mensalista || RS[u.id].pre) && !RS[u.id].espera && ts(u) <= dl).sort((a, b) => ts(a) - ts(b));  // mensalistas que responderam no prazo
  const rest = dentroI.filter((u) => !prio.includes(u) && (inc || !RS[u.id].espera)).sort((a, b) => (RS[a.id].espera ? 1 : 0) - (RS[b.id].espera ? 1 : 0) || ts(a) - ts(b));  // demais, por ordem de chegada
  const pend = win ? us.filter((u) => u.mensalista && !RS[u.id]).length : 0;  // vagas ainda reservadas a mensalistas
  const vis = (p.visitantes || []).map((v) => ({ ...v, visitante: true }));
  const pr = [...vis, ...prio], slots = Math.max(0, p.max - pr.length - pend);
  return {
    dentro: [...pr.slice(0, p.max), ...rest.slice(0, slots)],
    espera: [...pr.slice(p.max), ...rest.slice(slots), ...inc ? [] : pun.sort((a, b) => ts(a) - ts(b))],
    fora: us.filter((u) => it(u) === "fora"),
    sem: us.filter((u) => !RS[u.id]),
    win,
    dl
  };
}
function nameRow(u, extra = "") {
  return `<div class="pl" ${FR("pel", u.nome)} style="padding:4px 0;border-top:1px solid #8883">${avatar(u, 28)}<div class="i">${esc(u.nome)}${u.mensalista ? ' <span class="tag b">M</span>' : ""}${u.visitante ? ' <span class="tag o">Visitante</span>' : ""}</div><span class="tag gr">${POSN[u.pos] || ""}</span>${extra}</div>`;
}
function viewPelada() {
  const p = curPel();
  if (!p) {
    closeP();
    return viewPeladas();
  }
  const hasM = Object.values(U).some((u) => u.mensalista);
  const L = lists(p), open = p.status === "aberta";
  const inD = L.dentro.some((u) => u.id === ME.id), eIdx = L.espera.findIndex((u) => u.id === ME.id);
  const mine = RS[ME.id] && RS[ME.id].intent;
  let st = mine === "fora" ? '<span class="xb">✕</span> Você está FORA' : inD ? "✅ Você está DENTRO" : eIdx >= 0 ? `⏳ Lista de espera (posição ${eIdx + 1})` : "Você ainda não respondeu";
  let h = `<button class="s" style="margin-bottom:10px" onclick="closeP();render()">← Peladas</button>
  <div class="card"><h3>${esc(p.titulo)}</h3><div class="m">${fdate(p.data)} · <span class="tag ${STATUS[p.status][1]}">${STATUS[p.status][0]}</span></div>${localHtml(p.local)}
  <div class="m" style="margin-top:6px">Vagas: <b>${Math.min(L.dentro.length, p.max)}/${p.max}</b> · Espera: <b>${L.espera.length}</b></div>
  ${open && hasM ? L.win ? `<div class="m">⏱ Mensalistas têm prioridade até <b>${fms(L.dl)}</b>. Depois disso, as vagas livres são de quem confirmar primeiro.</div>` : '<div class="m">Prazo dos mensalistas encerrado: vagas livres por ordem de confirmação.</div>' : ""}
  ${ME.mensalista ? '<div class="m">Você é mensalista.</div>' : ""}`;
  if (open) h += `<div class="big">${st}</div><div class="row"><button class="p on" onclick="setRsvp('${jsa(ME.id)}','dentro')">Estou dentro</button><button class="p offb" onclick="setRsvp('${jsa(ME.id)}','fora')">Estou fora</button></div>`;
  h += `<button class="s" style="width:100%;margin-top:8px" onclick="copyLista()">📋 Copiar lista (${L.dentro.length} confirmados${L.espera.length ? " + " + L.espera.length + " na espera" : ""})</button></div>`;
  h += FIL("pel");
  if (p.status !== "aberta" && p.times) h += viewTimes(p);
  else {
    // Lista única: as quatro seções num só card. Admin (pelada aberta) muda cada jogador ali mesmo.
    const ed = isAdm() && open;
    const B = (u, s) => ed && !u.visitante ? `<span class="ab"><button class="s ${s === "d" ? "on" : ""}" onclick="setRsvp('${jsa(u.id)}','dentro')" aria-label="Dentro">Dentro</button><button class="s ${s === "e" ? "wt" : ""}" onclick="toEspera('${jsa(u.id)}')" aria-label="Espera">Espera</button><button class="s ${s === "f" ? "offb" : ""}" onclick="setRsvp('${jsa(u.id)}','fora')" aria-label="Fora">Fora</button></span>` : "";
    const SEC = (t, rows, empty) => `<div class="sec"><h4>${t}</h4>${rows || `<span class="m">${empty}</span>`}</div>`;
    h += `<div class="card"><h3>📋 Lista${ed ? ' <small class="m">(toque para mudar)</small>' : ""}</h3>` + SEC(`✅ Dentro (${L.dentro.length})`, L.dentro.slice().sort(byNome).map((u) => nameRow(u, B(u, "d"))).join(""), "Ninguém") + (L.espera.length ? SEC(`⏳ Espera (${L.espera.length})`, L.espera.map((u, i) => nameRow(u, `${isAdm() && RS[u.id] && RS[u.id].espera ? '<span class="tag r">punição</span>' : ""}<small>${i + 1}º</small>${B(u, RS[u.id] && RS[u.id].espera ? "e" : "")}`)).join(""), "") : "") + SEC(`<span class="xb">✕</span> Fora (${L.fora.length})`, L.fora.slice().sort(byNome).map((u) => nameRow(u, B(u, "f"))).join(""), "Ninguém") + SEC(`Sem resposta (${L.sem.length})`, L.sem.slice().sort(byNome).map((u) => nameRow(u, B(u, ""))).join(""), "Todos responderam") + "</div>";
  }
  h += viewVotacao(p);
  if (isAdm()) h += viewApuracao(p);
  if (isAdm()) h += viewAdminP(p, L);
  return h;
}
async function copyLista() {
  const p = curPel(), L = lists(p), nomes = L.dentro.slice().sort(byNome).map((u, i) => `${i + 1}. ${u.nome}`);
  const esp = L.espera.map((u, i) => `${i + 1}. ${u.nome}`);  // espera na ordem da fila, não alfabética
  const t = `⚽ ${p.titulo}
${fdate(p.data)}

✅ Confirmados (${nomes.length}):
${nomes.join("\n") || "(ninguém ainda)"}` + (esp.length ? `

⏳ Lista de espera (${esp.length}):
${esp.join("\n")}` : "");
  try {
    await navigator.clipboard.writeText(t);
    alert("Lista copiada!");
  } catch (e) {
    const a = document.createElement("textarea");
    a.value = t;
    document.body.appendChild(a);
    a.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_) {
    }
    a.remove();
    alert(ok ? "Lista copiada!" : "Não consegui copiar.");
  }
}
function viewTimes(p) {
  return p.times.map((t, i) => `<div class="card"><h3>${["🟢", "🔵", "🟡", "🔴", "🟣", "🟠", "⚪", "⚫"][i % 8]} Time ${i + 1}</h3>
  <div class="m">${t.jogadores.length} jogadores${isAdm() ? ` · média das notas <b>${avg(t.jogadores.map((j) => rate(j.id).nota || 5)).toFixed(2)}</b> · resistência <b>${avg(t.jogadores.map((j) => rate(j.id).vel || 5)).toFixed(2)}</b>` : ""}</div>
  <div class="m" style="margin:4px 0 8px">${Balance.POS.map((x) => {
    const c = t.jogadores.filter((j) => j.pos === x).length;
    return c ? `${c} ${POSN[x].toLowerCase()}` : "";
  }).filter(Boolean).join(" · ")}</div>
  ${t.jogadores.slice().sort(byNome).map((j) => `<div class="pl" ${FR("pel", j.nome)} style="padding:5px 0;border-top:1px solid #8883">${avatar(U[j.id] || j, 28)}<div class="i">${esc(j.nome)}</div><span class="tag gr">${POSN[j.pos]}</span></div>`).join("")}</div>`).join("");
}
