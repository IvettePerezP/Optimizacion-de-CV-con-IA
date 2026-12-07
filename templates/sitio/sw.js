// Guarda las herramientas para abrirlas sin internet. Nunca guarda tu CV ni las respuestas del servidor.
const CACHE = 'mimatucv-{{ version }}';
const PAGINAS = ['/', '/crear-cv', '/soy-apto', '/linkedin', '/sin-conexion'];
const ARCHIVOS = ['sitio.css', 'app.js', 'menu.js', 'comun.js', 'crear.js', 'inicio.js', 'linkedin.js'].map((a) => `/static/${a}?v={{ version }}`);

self.addEventListener('install', (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll([...PAGINAS, ...ARCHIVOS, '/static/bricolage.woff2', '/static/logo.svg'])));
});
self.addEventListener('activate', (e) => e.waitUntil(
  caches.keys().then((claves) => Promise.all(claves.filter((c) => c !== CACHE).map((c) => caches.delete(c)))).then(() => self.clients.claim()),
));
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).catch(async () => (await caches.match(url.pathname)) || caches.match('/sin-conexion')));
  } else if (url.pathname.startsWith('/static/')) {
    e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request)));
  }
});
