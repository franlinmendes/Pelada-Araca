// Pelada Raiz: aba "Grupo e avisos" (admin).
// Nome do grupo, padrões de nova pelada, link do grupo do WhatsApp e celulares.
// ----------------------------------------------------------------------

function viewCfg() {
  const g = GR || {};
  return `<div class="card"><h3>⚙️ Dados do grupo</h3>
  <label>Nome do grupo</label><input id="gc_n" maxlength="60" value="${esc(g.nome || "")}">
  <label>Vagas padrão de uma nova pelada</label><input id="gc_v" type="number" inputmode="numeric" min="2" max="100" value="${g.vagasPadrao || 20}">
  <label>Local padrão (opcional)</label><input id="gc_l" value="${esc(g.localPadrao || "")}" placeholder="Link do Waze/Google Maps ou endereço" autocomplete="off">
  <button class="p" onclick="saveGrupoCfg()">Salvar dados do grupo</button></div>
  <div class="card"><h3>💬 Grupo do WhatsApp</h3>
  <p class="m">Os times e os avisos podem ser enviados ao grupo. O link fica guardado só para administradores.</p>
  <label>Link de convite do grupo</label><input id="g_l" placeholder="https://chat.whatsapp.com/..." value="${esc(GRP)}">
  <button class="p" onclick="saveGrupo()">Salvar link do grupo</button></div>
  <div class="card"><h3>📲 Celulares para aviso</h3>
  ${CT.map((c, i) => `<div class="pl" style="margin:6px 0"><div class="i">${esc(c.nome || "(sem nome)")}<br><small>${esc(c.tel)}</small></div><button class="d" onclick="delC(${i})">✕</button></div>`).join("") || '<p class="m">Nenhum número.</p>'}
  <label>Nome</label><input id="c_nn"><label>Celular (DDD + número, ex: 81999998888)</label><input id="c_t" type="tel" inputmode="tel">
  <button class="p" onclick="addC()">Adicionar número</button></div>`;
}
async function saveGrupoCfg() {
  const nome = $("#gc_n").value.trim(), vv = $("#gc_v").value.trim(), v = /^\d+$/.test(vv) ? +vv : NaN, loc = normLocal($("#gc_l").value);
  if (nome.length < 2 || nome.length > 60) return alert("O nome do grupo deve ter de 2 a 60 caracteres.");
  if (!(v >= 2 && v <= MAXV)) return alert("Vagas padrão inválidas (de 2 a " + MAXV + ").");
  if (!loc.ok) return alert("Local inválido. Use um link do Waze ou do Google Maps, ou digite o endereço.");
  const { F, db } = FB, old = GR && GR.nome;
  try {
    await F.updateDoc(F.doc(db, ...gp()), { nome, vagasPadrao: v, localPadrao: loc.v });
    if (nome !== old) {
      // O nome aparece na tela de grupos de cada jogador (cópia no vínculo) e no convite por link.
      await Promise.all([...Object.values(U), ...UP, ...UI].map((u) => F.updateDoc(F.doc(db, ...gp(), "membros", u.id), { grupoNome: nome }).catch(() => {
      })));
      await Promise.all(CVE.map((c) => F.updateDoc(F.doc(db, ...gp(), "convites", c.id), { grupoNome: nome }).catch(() => {
      })));
      if (GR && GR.codigo) await F.updateDoc(F.doc(db, "codigos", GR.codigo), { nome }).catch(() => {
      });
    }
    alert("Dados do grupo salvos.");
  } catch (e) {
    alert(errMsg(e));
  }
}
async function saveCT(l) {
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "config", "contatos"), { lista: l }, { merge: true });
  } catch (e) {
    alert(errMsg(e));
  }
}
async function saveGrupo() {
  const g = $("#g_l").value.trim();
  if (g && !/^https:\/\/chat\.whatsapp\.com\/[A-Za-z0-9]+$/.test(g)) return alert("Link inválido. Use o link de convite do grupo (https://chat.whatsapp.com/...).");
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "config", "contatos"), { grupo: g }, { merge: true });
    alert(g ? "Link do grupo salvo." : "Link do grupo removido.");
  } catch (e) {
    alert(errMsg(e));
  }
}
function addC() {
  const tel = digits($("#c_t").value);
  if (tel.length < 10) return alert("Número inválido. Use DDD + número.");
  saveCT([...CT, { nome: $("#c_nn").value.trim(), tel: tel.length <= 11 ? "55" + tel : tel }]);
}
function delC(i) {
  saveCT(CT.filter((_, j) => j !== i));
}
