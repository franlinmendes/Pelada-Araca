// Pelada Raiz: início do app e atualização automática de versão.
// ----------------------------------------------------------------------

setInterval(() => {
  if (curP) softRender();
}, 6e4);
boot();
if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
  navigator.serviceWorker.register("sw.js");
  // Quando uma versão nova assume, recarrega para não ficar rodando código velho.
  let reloaded = false;
  const reload = () => {
    if (reloaded) return;
    const a = document.activeElement;
    if (a && /INPUT|TEXTAREA|SELECT/.test(a.tagName) && !document.hidden) return;
    reloaded = true;
    location.reload();
  };
  if (navigator.serviceWorker.controller) navigator.serviceWorker.addEventListener("controllerchange", () => {
    reload();
    document.addEventListener("visibilitychange", reload);
    document.addEventListener("focusout", () => setTimeout(reload, 300));
  });
}
