// Pelada Raiz: texto de regras do grupo.
// ----------------------------------------------------------------------

// O texto de regras é de cada grupo (grupo novo começa sem regras).
function viewRegras() {
  const T = REG;
  if (isAdm()) return `<div class="card"><h3>📜 Regras da pelada</h3><p class="m">Só administradores editam. Este texto aparece para todos os jogadores. Lembre de tocar em Salvar.</p>
  <textarea id="rg_t" maxlength="5000" style="min-height:420px" placeholder="Escreva aqui as regras da pelada...">${esc(T)}</textarea>
  <button class="p" onclick="saveRegras()">Salvar regras</button>
  <p class="m">Enquanto o texto estiver vazio, o menu Regras não aparece para os jogadores.</p></div>`;
  return `<div class="card"><h3>📜 Regras da pelada</h3><p style="white-space:pre-wrap;line-height:1.5">${esc(T)}</p></div>`;
}
async function saveRegras() {
  try {
    await FB.F.setDoc(FB.F.doc(FB.db, ...gp(), "regras", "geral"), { texto: $("#rg_t").value.trim(), ts: Date.now() });
    alert("Regras salvas.");
  } catch (e) {
    alert(errMsg(e));
  }
}
