// Pelada Raiz: aba "Convidar".
// Link de convite (com aprovação do admin) e convite por e-mail (o convidado
// confirma o e-mail, aceita e entra direto).
// ----------------------------------------------------------------------

async function copyTxt(t, ok) {
  try {
    await navigator.clipboard.writeText(t);
    alert(ok);
  } catch (e) {
    const a = document.createElement("textarea");
    a.value = t;
    document.body.appendChild(a);
    a.select();
    let r = false;
    try {
      r = document.execCommand("copy");
    } catch (_) {
    }
    a.remove();
    alert(r ? ok : "Não consegui copiar.");
  }
}
function viewConvite() {
  const link = convLink();
  let h = `<div class="card"><h3>🔗 Link de convite</h3><p class="m">Mande para quem você quer trazer para o grupo ${esc(gNome())}. Quem entrar pelo link fica aguardando a aprovação de um administrador.</p>`;
  if (link) h += `<input id="cv_l" readonly value="${esc(link)}" onclick="this.select()" aria-label="Link de convite">
    <div class="row"><button class="s" onclick="copyTxt(convMsg(),'Convite copiado!')">📋 Copiar convite</button><button class="s" onclick="location.href='https://wa.me/?text='+encodeURIComponent(convMsg())">WhatsApp</button>${navigator.share ? '<button class="s" onclick="navigator.share({text:convMsg()}).catch(()=>{})">Compartilhar</button>' : ""}</div>
    ${isAdm() ? '<button class="d" style="width:100%;margin-top:10px" onclick="resetCodigo()">Gerar novo link (o atual deixa de funcionar)</button>' : ""}`;
  else h += isAdm() ? '<button class="p" onclick="resetCodigo()">Gerar link de convite</button>' : '<p class="m">O grupo ainda não tem link de convite. Peça a um administrador.</p>';
  h += "</div>";
  if (!isAdm()) return h + '<p class="m" style="text-align:center">Convites por e-mail são enviados pelos administradores do grupo.</p>';
  h += `<div class="card"><h3>✉️ Convidar por e-mail</h3><p class="m">A pessoa vê o convite ao entrar no app com este e-mail (se ainda não tiver conta, cria uma) e entra no grupo quando aceitar, sem outra aprovação. O app não envia e-mail sozinho: depois de convidar, use <b>Avisar</b>.</p>
  <label for="iv_e">E-mail</label><input id="iv_e" type="email" autocomplete="off" placeholder="nome@exemplo.com"><button class="p" onclick="inviteEmail()">Convidar</button>`;
  if (CVE.length) h += `<h4 style="margin:14px 0 4px">Convites aguardando resposta (${CVE.length})</h4>` + CVE.map((c) => `<div class="pl" style="padding:6px 0;border-top:1px solid #8883"><div class="i" style="word-break:break-all">${esc(c.email)}<br><small>${fms(c.ts || 0)} · por ${esc(c.por || "")}</small></div>
    <button class="s" onclick="avisarEmail('${jsa(c.id)}')">Avisar</button><button class="d" onclick="cancelInv('${jsa(c.id)}')">Cancelar</button></div>`).join("");
  return h + "</div>";
}
async function resetCodigo() {
  if (GR && GR.codigo && !confirm("Gerar um link novo? Quem tiver o link atual não vai mais conseguir pedir para entrar.")) return;
  try {
    await setCodigo(G, gNome(), GR && GR.codigo);
  } catch (e) {
    alert(errMsg(e));
  }
}
function emailMsg() {
  return `Olá! Você foi convidado para o grupo ${gNome()} no Pelada Raiz.

Entre em ${appUrl()} com este e-mail (se ainda não tiver conta, crie uma com ele) e toque em Aceitar no convite.`;
}
function avisarEmail(email) {
  location.href = "mailto:" + encodeURIComponent(email) + "?subject=" + encodeURIComponent("Convite: " + gNome() + " no Pelada Raiz") + "&body=" + encodeURIComponent(emailMsg());
}
async function inviteEmail() {
  const e = $("#iv_e").value.trim().toLowerCase();
  if (!/^[^\s@\/]+@[^\s@\/]+\.[^\s@\/]+$/.test(e)) return alert("E-mail inválido.");
  const ja = [...Object.values(U), ...UP, ...UI].find((u) => String(u.email || "").toLowerCase() === e);
  if (ja && ja.status === "aprovado") return alert(ja.nome + " já está no grupo.");
  if (CVE.some((c) => c.id === e)) return alert("Este e-mail já tem um convite aguardando resposta.");
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "convites", e), { email: e, gid: G, grupoNome: gNome(), por: ME.nome, porUid: ME.id, ts: Date.now() });
    $("#iv_e").value = "";
    if (confirm("Convite criado para " + e + ".\n\nQuer avisar a pessoa por e-mail agora?")) avisarEmail(e);
  } catch (x) {
    alert(errMsg(x));
  }
}
async function cancelInv(id) {
  if (!confirm("Cancelar o convite para " + id + "?")) return;
  try {
    await FB.F.deleteDoc(FB.F.doc(FB.db, ...gp(), "convites", id));
  } catch (e) {
    alert(errMsg(e));
  }
}
