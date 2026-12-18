// Pelada Raiz: utilidades sem estado.
// Texto e escape (esc para HTML, jsa para onclick), datas, filtro de listas,
// fotos (recorte, compressão e validação) e local da pelada.
// ----------------------------------------------------------------------

const MAXU = 100, MAXV = 100;
const POSN = { goleiro: "Goleiro", zagueiro: "Zagueiro", meia: "Meia", atacante: "Atacante" };
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
// Texto que vai dentro de uma string JS num atributo onclick="f('...')": escapa barra, aspas simples e quebras, e depois o HTML.
const jsa = (s) => esc(String(s == null ? "" : s).replace(/\\/g, "\\\\").replace(/'/g, "\\'").replace(/\r?\n/g, "\\n"));
const avg = (a) => a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0;
const digits = (t) => String(t).replace(/\D/g, "");
const ageOf = (u) => {
  if (u.nascimento) {
    const b = new Date(u.nascimento + "T00:00:00"), n = new Date();
    let a = n.getFullYear() - b.getFullYear();
    if (n < new Date(n.getFullYear(), b.getMonth(), b.getDate())) a--;
    return a;
  }
  return u.idade || 0;
};
// Datas e horas usam os seletores nativos (calendário e relógio); o valor já vem em ISO (aaaa-mm-dd / hh:mm, 24h).
const isoDay = (d) => {
  const z = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())}`;
};
const todayISO = () => isoDay(new Date());
const isoOk = (v) => {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || "");
  if (!m) return "";
  const y = +m[1], mo = +m[2], d = +m[3], x = new Date(y, mo - 1, d);
  return y >= 1900 && x.getFullYear() === y && x.getMonth() === mo - 1 && x.getDate() === d ? v : "";
};
const birthMax = () => {
  const d = new Date();
  d.setFullYear(d.getFullYear() - 10);
  return isoDay(d);
};
// tipo 'nasc': de 1900 até 10 anos atrás; tipo 'pel': de hoje em diante.
const DATEIN = (id, v = "", tipo = "nasc") => `<input id="${id}" type="date" ${tipo === "pel" ? `min="${todayISO()}"` : `min="1900-01-01" max="${birthMax()}"`} value="${esc(isoOk(v))}">`;
const TIMEIN = (id, v = "") => `<input id="${id}" type="time" step="60" value="${esc(v)}">`;
let PH = {}, PHRM = {};
const norm = (t) => String(t || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
const byNome = (a, b) => String(a.nome).localeCompare(String(b.nome), "pt", { sensitivity: "base" });
let FQ = {};
const FIL = (s) => `<input class="fq" data-scope="${s}" type="search" placeholder="🔍 Buscar jogador..." autocomplete="off" oninput="doFilter(this)">`;
const FR = (s, n) => `data-s="${s}" data-n="${esc(norm(n))}"`;
function doFilter(el) {
  FQ[el.dataset.scope] = el.value;
  applyFilters();
}
function applyFilters() {
  document.querySelectorAll("input.fq").forEach((i) => {
    const q = FQ[i.dataset.scope] || "";
    if (i.value !== q) i.value = q;
    const k = norm(q.trim());
    document.querySelectorAll(`[data-s="${i.dataset.scope}"]`).forEach((r) => {
      r.style.display = r.dataset.n.includes(k) ? "" : "none";
    });
  });
}
function showPhoto(id) {
  const u = U[id] || (ME && ME.id === id ? ME : null);
  if (!u || !u.foto) return;
  const d = document.createElement("div");
  d.className = "modal";
  d.onclick = () => {
    d.remove();
    render();
  };
  if (!fotoOk(u.foto)) return;
  d.innerHTML = `<div style="text-align:center"><img class="zoom" src="${esc(u.foto)}" alt=""><div style="color:#fff;margin-top:8px;font-weight:700">${esc(u.nome)}</div></div>`;
  document.body.appendChild(d);
}
// Só aceita foto em base64 (nada de aspas ou código dentro do src).
const fotoOk = (f) => typeof f === "string" && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(f);
const avatar = (u, s = 32) => u && fotoOk(u.foto) ? `<img ${u.id ? `class="av" onclick="event.stopPropagation();showPhoto('${jsa(u.id)}')" ` : ""}src="${esc(u.foto)}" alt="" style="width:${s}px;height:${s}px;border-radius:50%;object-fit:cover;flex:none">` : `<span style="width:${s}px;height:${s}px;border-radius:50%;background:var(--g2);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-weight:700;flex:none;font-size:${Math.round(s * 0.45)}px">${esc((u && u.nome || "?")[0].toUpperCase())}</span>`;
const hasPh = (p, u) => !!PH[p] || !PHRM[p] && !!(u && u.foto);
const photoField = (p, u) => `<div class="pl" style="margin:6px 0"><span id="ph_${p}">${avatar(PH[p] ? { foto: PH[p], nome: "" } : PHRM[p] ? { nome: u && u.nome || "?" } : u, 64)}</span>
  <div class="i"><button type="button" class="s" onclick="this.nextElementSibling.click()">📷 ${hasPh(p, u) ? "Trocar foto" : "Adicionar foto"}</button><input type="file" accept="image/*" hidden onchange="pickPhoto('${p}',this)">
  <button type="button" class="d" id="phrm_${p}" style="margin-left:6px;${hasPh(p, u) ? "" : "display:none"}" onclick="removePhoto('${p}',${u && u.foto ? "true" : "false"},'${esc((u && u.nome || "?").replace(/['\\]/g, ""))}')">Remover</button></div></div>`;
// Remove a foto escolhida agora; se já havia foto salva, ela é apagada ao salvar.
function removePhoto(p, saved, nome) {
  delete PH[p];
  PHRM[p] = saved;
  const e = $("#ph_" + p);
  if (e) e.innerHTML = avatar({ nome }, 64);
  const b = $("#phrm_" + p);
  if (b) b.style.display = "none";
}
function pickPhoto(p, inp) {
  const f = inp.files[0];
  if (!f) return;
  const url = URL.createObjectURL(f), img = new Image();
  img.onload = () => {
    const c = document.createElement("canvas");
    c.width = c.height = 192;
    const m = Math.min(img.width, img.height);
    c.getContext("2d").drawImage(img, (img.width - m) / 2, (img.height - m) / 2, m, m, 0, 0, 192, 192);
    let q = 0.75, d = c.toDataURL("image/jpeg", q);
    while (d.length > 28e3 && q > 0.3) {
      q -= 0.1;
      d = c.toDataURL("image/jpeg", q);
    }
    PH[p] = d;
    PHRM[p] = false;
    URL.revokeObjectURL(url);
    const rb = $("#phrm_" + p);
    if (rb) rb.style.display = "";
    const e = $("#ph_" + p);
    if (e) e.innerHTML = avatar({ foto: PH[p], nome: "" }, 64);
  };
  img.onerror = () => alert("Não foi possível ler essa imagem.");
  img.src = url;
}
// Local da pelada: aceita link do Waze/Google Maps (inclusive texto compartilhado) ou um endereço digitado.
const MAPHOSTS = /^(www\.)?(google\.[a-z]{2,3}(\.[a-z]{2})?\/maps|maps\.google\.[a-z]{2,3}(\.[a-z]{2})?|maps\.app\.goo\.gl|goo\.gl\/maps|waze\.com|ul\.waze\.com)(\/|\?|$)/i;
function normLocal(t) {
  t = (t || "").trim();
  if (!t) return { ok: true, v: "" };
  const m = t.match(/https?:\/\/[^\s]+/i);
  if (m) return MAPHOSTS.test(m[0].replace(/^https?:\/\//i, "")) ? { ok: true, v: m[0].slice(0, 300) } : { ok: false };
  return { ok: true, v: t.slice(0, 200) };
}
const localUrl = (v) => !v ? "" : /^https?:\/\//i.test(v) ? v : "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(v);
const localHtml = (v) => !v ? "" : `<div class="m" style="margin-top:6px">📍 ${/^https?:\/\//i.test(v) ? "" : esc(v) + " · "}<a href="${esc(localUrl(v))}" target="_blank" rel="noopener">Abrir no mapa</a></div>`;
const fdate = (s) => {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(s || "");
  return m ? `${m[3]}/${m[2]}/${m[1]} ${m[4]}:${m[5]}` : "";
};
