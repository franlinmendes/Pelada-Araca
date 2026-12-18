// Pelada Raiz: service worker.
// Busca sempre na rede primeiro e usa o cache só quando o aparelho está sem conexão.
// Troque o nome do cache (C) a cada publicação para os aparelhos receberem a versão nova.
const C = 'pelada-raiz-v1';
const ARQUIVOS = [
  './', './index.html', './css/app.css',
  './js/util.js',
  './js/estado.js',
  './js/dados.js',
  './js/render.js',
  './js/grupos.js',
  './js/convites.js',
  './js/conta.js',
  './js/regras.js',
  './js/problemas.js',
  './js/ajuda.js',
  './js/perfil.js',
  './js/peladas.js',
  './js/votacao.js',
  './js/pelada-admin.js',
  './js/jogadores.js',
  './js/grupo-config.js',
  './js/main.js',
  './balance.js', './firebase-config.js', './manifest.json',
  './icon-192.png', './icon-512.png', './icon-maskable-512.png', './apple-touch-icon.png',
  './favicon-48.png', './logo-192.png', './logo-256.png'
];

self.addEventListener('install', (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(C).then((c) => c.addAll(ARQUIVOS)));
});

self.addEventListener('activate', (e) => e.waitUntil(
  caches.keys().then((k) => Promise.all(k.filter((x) => x !== C).map((x) => caches.delete(x))))
));

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    fetch(e.request, { cache: 'no-cache' })
      .then((r) => {
        const copia = r.clone();
        caches.open(C).then((x) => x.put(e.request, copia));
        return r;
      })
      .catch(() => caches.match(e.request))
  );
});
