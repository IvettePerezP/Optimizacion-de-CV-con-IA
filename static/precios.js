const $ = (s) => document.querySelector(s);
const aviso = $('#aviso-pago');
const leer = (clave) => { try { return localStorage.getItem(clave) || ''; } catch { return ''; } };
const guardar = (clave, valor) => { try { localStorage.setItem(clave, valor); } catch { /* sin almacenamiento */ } };
const MENSAJES = {
  activo: 'Tu pase está activo. Guarda tu código y ya puedes generar documentos.',
  pendiente: 'Tu pago sigue pendiente. Si pagaste en efectivo puede tardar; guarda tu código y vuelve a revisarlo aquí.',
  vencido: 'Este pase ya venció.',
  invalido: 'No encontramos un pago aprobado con ese código.',
};

async function pedir(url, datos) {
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || 'Algo falló. Intenta de nuevo.');
  return d;
}

async function revisar(codigo) {
  aviso.textContent = 'Revisando tu pago…';
  try {
    const { estado } = await pedir('/pago/estado', { codigo });
    aviso.textContent = MENSAJES[estado];
    if (estado === 'activo') guardar('pase', codigo);
    return estado;
  } catch (e) { aviso.textContent = e.message; }
}

$('#pagar').addEventListener('click', async (e) => {
  e.target.disabled = true;
  aviso.textContent = 'Abriendo Mercado Pago…';
  try {
    const { url, codigo } = await pedir('/pago/crear', {});
    guardar('pase-nuevo', codigo);
    location.href = url;
  } catch (error) { aviso.textContent = error.message; e.target.disabled = false; }
});
$('#recuperar').addEventListener('submit', (e) => { e.preventDefault(); revisar($('#codigo').value.trim()); });

const vuelta = new URLSearchParams(location.search).get('pago');
const codigo = (vuelta && leer('pase-nuevo')) || leer('pase') || leer('pase-nuevo');
$('#codigo').value = codigo;
if (vuelta === 'error') aviso.textContent = 'El pago no se completó. Puedes intentarlo de nuevo.';
else if (vuelta && codigo) {
  revisar(codigo).then((estado) => { if (vuelta === 'listo' && estado === 'pendiente') setTimeout(() => revisar(codigo), 5000); });
}
