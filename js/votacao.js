// Pelada Raiz: votação de notas depois da pelada e apuração (admin).
// ----------------------------------------------------------------------

const NOTAS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
function viewVotacao(p) {
  if (!p.votacaoAte || p.status !== "finalizada") return "";
  const open = Date.now() < p.votacaoAte, part = p.participantes || [], mine = part.includes(ME.id);
  let h = '<div class="card"><h3>🗳 Votação de notas</h3>';
  if (!open) return h + '<div class="m">Votação encerrada.</div></div>';
  h += `<div class="m">Aberta até <b>${fms(p.votacaoAte)}</b>.</div>`;
  if (!mine) return h + '<div class="m">Só quem jogou esta pelada pode votar.</div></div>';
  const my = (VT[ME.id] || {}).notas || {};
  h += '<p class="m">Dê uma nota inteira de 1 a 10 aos outros jogadores. Os votos são anônimos e você pode alterá-los até o fim do prazo.</p>' + FIL("vot");
  h += part.filter((id) => id !== ME.id && U[id]).sort((a, b) => byNome(U[a], U[b])).map((id) => {
    const cur = VD[id] !== void 0 ? VD[id] : my[id];
    return `<div ${FR("vot", U[id].nome)} style="padding:6px 0;border-top:1px solid #8883"><div class="pl">${avatar(U[id], 28)}<div class="i">${esc(U[id].nome)} <small>${POSN[U[id].pos] || ""}</small></div></div>
    <div class="nt">${NOTAS.map((n) => `<label class="nb"><input type="radio" name="v_${esc(id)}" value="${n}" ${cur === n ? "checked" : ""} onchange="VD['${jsa(id)}']=${n}"><span>${n}</span></label>`).join("")}</div></div>`;
  }).join("");
  return h + '<button class="p" onclick="sendVotes()">Enviar votos</button></div>';
}
async function sendVotes() {
  const p = curPel(), notas = {};
  (p.participantes || []).filter((id) => id !== ME.id).forEach((id) => {
    const e = document.querySelector(`input[name="v_${CSS.escape(id)}"]:checked`);
    if (e) notas[id] = parseInt(e.value);
  });
  if (!Object.keys(notas).length) return alert("Dê pelo menos uma nota.");
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP, "votos", ME.id), { notas, ts: Date.now() });
    VD = {};
    alert("Votos enviados!");
  } catch (e) {
    alert(errMsg(e));
  }
}
// Admin: apuração. Média arredondada diferente da nota guardada => proposta de alteração.
function propostas(p) {
  const out = [], same = [];
  (p.participantes || []).forEach((id) => {
    if (!U[id]) return;
    const v = Object.values(VT).map((x) => x.notas && x.notas[id]).filter((n) => Number.isInteger(n) && n >= 1 && n <= 10);
    if (!v.length) return;
    const media = avg(v), para = Math.min(10, Math.max(1, Math.round(media))), de = (R[id] || {}).nota;
    (para !== de ? out : same).push({ id, media, para, de, n: v.length });
  });
  return { out, same };
}
function viewApuracao(p) {
  if (!p.votacaoAte || p.status !== "finalizada") return "";
  const open = Date.now() < p.votacaoAte, tot = (p.participantes || []).length;
  const nv = Object.keys(VT).length, faltam = (p.participantes || []).filter((id) => U[id] && !VT[id]);
  let h = `<div class="card"><h3>🗳 Apuração (admin)</h3><div class="big">${nv} de ${tot} jogadores votaram</div>
  ${faltam.length ? `<div class="m">Ainda não votaram: ${faltam.map((u) => U[u].nome).sort((a, b) => a.localeCompare(b, "pt")).map(esc).join(", ")}</div>` : '<div class="m">Todos votaram.</div>'}`;
  if (open) return h + `<button class="s" style="width:100%;margin-top:8px" onclick="endVote()">Encerrar votação agora</button></div>`;
  const { out, same } = propostas(p);
  const pend = out.filter((x) => !DC[x.id]);
  h += pend.length ? pend.sort((a, b) => byNome(U[a.id], U[b.id])).map((x) => `<div class="pl" style="padding:6px 0;border-top:1px solid #8883">${avatar(U[x.id], 28)}<div class="i"><b>${esc(U[x.id].nome)}</b><br><small>nota ${x.de == null ? "—" : x.de} → sugerida <b>${x.para}</b> (média ${x.media.toFixed(2)} · ${x.n} de ${Math.max(tot - 1, 1)} votos)</small></div>
    <label class="sr" for="dc_${esc(x.id)}">Nota a aplicar</label><select id="dc_${esc(x.id)}" class="dcs" aria-label="Nota a aplicar para ${esc(U[x.id].nome)}">${opts(x.para)}</select>
    <button class="s on" onclick="decide('${jsa(x.id)}','aceita',+document.getElementById('dc_${jsa(x.id)}').value,${x.para})">Aceitar</button><button class="d" onclick="decide('${jsa(x.id)}','negada',${x.para},${x.para})">Negar</button></div>`).join("") : '<p class="m">Nenhuma alteração pendente.</p>';
  // Decisões vêm do registro (DC): depois de aceitar, a nota nova fica igual à média e a proposta deixa de existir.
  const dec = Object.keys(DC).filter((id) => U[id]).sort((a, b) => byNome(U[a], U[b]));
  if (dec.length) h += `<div class="m" style="margin-top:8px">Decididas: ${dec.map((id) => `${esc(U[id].nome)} (${DC[id].status}: ${DC[id].de ?? "—"} → ${DC[id].para}${DC[id].sugerida != null && DC[id].sugerida !== DC[id].para ? ", sugerida " + DC[id].sugerida : ""})`).join(", ")}</div>`;
  if (pend.length) h += '<p class="m" style="margin-top:8px">Você pode trocar a nota na lista antes de tocar em Aceitar.</p>';
  if (same.length) h += `<div class="m" style="margin-top:4px">${same.length} jogador(es) sem mudança de nota.</div>`;
  return h + "</div>";
}
async function decide(id, status, para, sugerida) {
  const { F, db } = FB, de = (R[id] || {}).nota;
  if (!(Number.isInteger(para) && para >= 1 && para <= 10)) return alert("Escolha uma nota de 1 a 10.");
  try {
    if (status === "aceita") await F.setDoc(F.doc(db, ...gp(), "ratings", id), { nota: para }, { merge: true });
    await F.setDoc(F.doc(db, ...gp(), "peladas", curP, "decisoes", id), { status, de: de == null ? null : de, para, sugerida: sugerida ?? para, por: ME.id, ts: Date.now() });
  } catch (e) {
    alert(errMsg(e));
  }
}
async function endVote() {
  if (!confirm("Encerrar a votação agora?")) return;
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP), { votacaoAte: Date.now() });
  } catch (e) {
    alert(errMsg(e));
  }
}
async function toEspera(uid) {
  if (RS[uid] && RS[uid].espera) return;
  if (!confirm("Enviar " + (U[uid] || {}).nome + " para o fim da lista de espera (punição)?")) return;
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP, "rsvps", uid), { intent: "dentro", ts: (RS[uid] || {}).ts || Date.now(), by: ME.id, espera: true });
  } catch (e) {
    alert(errMsg(e));
  }
}
async function setRsvp(uid, intent) {
  const cur = RS[uid] && RS[uid].intent;
  if (cur === intent && !(isAdm() && RS[uid].espera)) return;
  // Jogador punido (mandado para a espera pelo admin) continua punido ao mudar a própria resposta; só o admin tira a punição.
  const d = { intent, ts: Date.now(), by: ME.id };
  if (!isAdm() && RS[uid] && RS[uid].espera) d.espera = true;
  // Admin tirando a punição de quem já tinha confirmado: volta à posição original (mantém o horário da confirmação).
  if (isAdm() && cur === "dentro" && intent === "dentro" && RS[uid].espera && RS[uid].ts) d.ts = RS[uid].ts;
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "peladas", curP, "rsvps", uid), d);
  } catch (e) {
    alert(errMsg(e));
  }
}
