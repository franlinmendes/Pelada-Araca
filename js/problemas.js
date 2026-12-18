// Pelada Raiz: relatar problemas (jogador) e lista de relatos (admin).
// ----------------------------------------------------------------------

function viewReport() {
  if (sentOk) return `<div class="card"><h3>✅ Obrigado!</h3><p class="m">Seu relato foi enviado aos administradores.</p>
  <button class="p" onclick="sentOk=false;render()">Enviar outro relato</button></div>`;
  return `<div class="card"><h3>🐞 Relatar Problemas</h3>
  <p class="m">Descreva o que aconteceu: em que tela você estava, o que tentou fazer e o que apareceu. Os administradores vão receber o seu relato.</p>
  <label>Descrição do problema</label><textarea id="r_t" maxlength="1000" placeholder="Ex.: ao tocar em &quot;Estou dentro&quot; apareceu uma mensagem de erro..."></textarea>
  <button class="p" onclick="sendReport()">Enviar relato</button></div>`;
}
async function sendReport() {
  const t = $("#r_t").value.trim();
  if (t.length < 10) return alert("Descreva o problema com um pouco mais de detalhes (mínimo 10 caracteres).");
  try {
    await FB.F.addDoc(FB.F.collection(FB.db, ...gp(), "problemas"), { uid: ME.id, nome: ME.nome, email: ME.email || "", texto: t, ts: Date.now(), status: "aberto", aparelho: navigator.userAgent.slice(0, 200) });
    sentOk = true;
    render();
  } catch (e) {
    alert(errMsg(e));
  }
}
function viewProblemas() {
  if (!PRB.length) return '<div class="card m">Nenhum problema reportado.</div>';
  return PRB.map((x) => `<div class="card"><div class="pl"><div class="i"><b>${esc(x.nome)}</b> <small>${esc(x.email)}</small><br><small>${fms(x.ts)}</small></div>
  <span class="tag ${x.status === "resolvido" ? "" : "r"}">${x.status === "resolvido" ? "Resolvido" : "Aberto"}</span></div>
  <p style="white-space:pre-wrap;margin:8px 0">${esc(x.texto)}</p><p class="m" style="word-break:break-all">${esc(x.aparelho || "")}</p>
  <div class="row"><button class="s" onclick="setProb('${jsa(x.id)}','${x.status === "resolvido" ? "aberto" : "resolvido"}')">${x.status === "resolvido" ? "Reabrir" : "Marcar como resolvido"}</button><button class="d" onclick="delProb('${jsa(x.id)}')">Excluir</button></div></div>`).join("");
}
async function setProb(id, status) {
  try {
    await FB.F.updateDoc(FB.F.doc(FB.db, ...gp(), "problemas", id), { status });
  } catch (e) {
    alert(errMsg(e));
  }
}
async function delProb(id) {
  if (!confirm("Excluir este relato?")) return;
  try {
    await FB.F.deleteDoc(FB.F.doc(FB.db, ...gp(), "problemas", id));
  } catch (e) {
    alert(errMsg(e));
  }
}
