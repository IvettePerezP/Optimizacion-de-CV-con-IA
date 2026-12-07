if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => { /* la página funciona igual sin él */ });

// Android: el navegador avisa cuando se puede instalar y mostramos el botón en /app
const instalar = document.querySelector('#instalar');
if (instalar) {
  let invitacion = null;
  addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    invitacion = e;
    instalar.hidden = false;
  });
  instalar.addEventListener('click', () => { instalar.hidden = true; invitacion.prompt(); });
}
