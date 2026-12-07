const $ = (s) => document.querySelector(s);
const MAX_VACANTES = 5;
let ultimo = null;
let tipoDoc = 'cv';

const leerCodigo = () => { try { return localStorage.getItem('pase') || ''; } catch { return ''; } };
const nodo = (etiqueta, texto, clase) => {
  const n = document.createElement(etiqueta);
  if (texto != null) n.textContent = texto;
  if (clase) n.className = clase;
  return n;
};

async function pedir(url, opciones) {
  let r;
  try { r = await fetch(url, { method: 'POST', ...opciones }); } catch { throw new Error('No hay conexión. Revisa tu internet e intenta de nuevo.'); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) {
    const e = new Error(d.error || (r.status === 413 ? 'El archivo pesa más de 4 MB.' : 'Algo falló. Intenta de nuevo.'));
    e.pago = d.pago;
    throw e;
  }
  return d;
}
const json = (datos) => ({ headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos) });

// ---------- Archivo ----------
const entrada = $('#cv');
const textoArchivo = $('#archivo').textContent;
entrada.addEventListener('change', () => { $('#archivo').textContent = entrada.files[0]?.name || textoArchivo; });
['dragover', 'dragleave', 'drop'].forEach((tipo) => $('#soltar').addEventListener(tipo, (e) => {
  e.preventDefault();
  $('#soltar').classList.toggle('encima', tipo === 'dragover');
  if (tipo === 'drop' && e.dataTransfer.files.length) {
    entrada.files = e.dataTransfer.files;
    entrada.dispatchEvent(new Event('change'));
  }
}));

// ---------- Vacantes ----------
function agregarVacante() {
  const n = $('#vacantes').children.length + 1;
  const caja = nodo('fieldset');
  caja.innerHTML = `<legend>Vacante ${n}</legend>
    <label>Puesto<input name="vacante_titulo" maxlength="200"></label>
    <label>Enlace de la vacante<input type="url" placeholder="https://" data-url></label>
    <label>Descripción<textarea name="vacante_desc" rows="4" placeholder="Pega aquí los requisitos"></textarea></label>
    <p class="aviso" role="status"></p>`;
  const [titulo, url] = caja.querySelectorAll('input');
  const desc = caja.querySelector('textarea');
  const aviso = caja.querySelector('.aviso');
  url.addEventListener('change', async () => {
    if (!url.value.startsWith('http')) return;
    aviso.textContent = 'Leyendo la vacante…';
    try {
      const d = await pedir('/extraer_vacante', json({ url: url.value }));
      if (d.titulo && !titulo.value) titulo.value = d.titulo;
      desc.value = d.descripcion;
      aviso.textContent = 'Listo. Revisa que la descripción esté completa.';
    } catch (e) { aviso.textContent = e.message; }
  });
  $('#vacantes').append(caja);
  $('#otra').hidden = n >= MAX_VACANTES;
}
$('#otra').addEventListener('click', agregarVacante);
agregarVacante();

// ---------- Revisión ----------
$('#forma').addEventListener('submit', async (e) => {
  e.preventDefault();
  const boton = $('#revisar');
  boton.disabled = true;
  $('#aviso').textContent = 'Revisando tu CV…';
  try {
    if (entrada.files[0].size > 4_000_000) throw new Error('El archivo pesa más de 4 MB. Guárdalo en un tamaño menor.');
    ultimo = await pedir('/analizar', { body: new FormData(e.target) });
    mostrar(ultimo, e.target.elements.ia.checked);
    $('#aviso').textContent = '';
  } catch (error) { $('#aviso').textContent = error.message; }
  boton.disabled = false;
});

function mostrar(d, pidioIa) {
  $('#puntaje').textContent = d.puntaje;
  $('#lectura').textContent = d.puntaje >= 80 ? 'Va muy bien. Solo faltan detalles.' : d.puntaje >= 55 ? 'Buena base. Con unos cambios sube bastante.' : 'Necesita cuidados. Empieza por la lista de abajo.';
  $('#areas').replaceChildren(...Object.entries(d.areas).map(([nombre, valor]) => {
    const fila = nodo('label', nombre);
    const barra = nodo('meter');
    Object.assign(barra, { min: 0, max: 100, low: 55, high: 80, optimum: 100, value: valor });
    fila.append(barra, nodo('b', valor));
    return fila;
  }));
  $('#acciones').replaceChildren(...(d.acciones.length ? d.acciones.map((a) => {
    const li = nodo('li');
    li.append(nodo('b', a.area), ' ', a.texto);
    return li;
  }) : [nodo('li', 'No encontramos fallas en las reglas básicas. Compara tu CV con una vacante para afinarlo.')]));

  $('#ia').hidden = !pidioIa;
  if (pidioIa) {
    const ia = d.ia || { resumen: 'Los consejos con IA no están disponibles por ahora. Tu puntaje no depende de ellos.', roles: [], consejos: [] };
    $('#ia-resumen').textContent = ia.resumen;
    $('#ia .datos').hidden = !d.ia;
    $('#ia-nivel').textContent = ia.nivel || '';
    $('#ia-roles').textContent = ia.roles.join(', ');
    $('#ia-consejos').replaceChildren(...ia.consejos.map((c) => nodo('li', c)));
  }

  $('#comparacion').hidden = !d.vacantes.length;
  $('#lista-vacantes').replaceChildren(...d.vacantes.map((v) => {
    const caja = nodo('article', null, 'vacante');
    caja.append(nodo('h3', v.titulo), nodo('p', `Tu CV incluye ${v.cobertura} % de las palabras clave. Similitud de texto: ${v.similitud} %.`));
    if (v.faltantes.length) caja.append(nodo('p', `Faltan: ${v.faltantes.join(', ')}. Agrega solo las que sí dominas.`));
    return caja;
  }));
  $('#documento').hidden = true;
  $('#aviso-doc').textContent = '';
  $('#resultados').hidden = false;
  $('#resultados').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  $('#resultados').focus({ preventScroll: true });
}

// ---------- Documentos ----------
const botonesDoc = document.querySelectorAll('[data-doc]');
botonesDoc.forEach((b) => b.addEventListener('click', async () => {
  const aviso = $('#aviso-doc');
  const v = ultimo.vacantes[0] || {};
  botonesDoc.forEach((x) => { x.disabled = true; });
  aviso.textContent = 'Escribiendo tu documento…';
  try {
    const d = await pedir('/generar_documento', json({ tipo: b.dataset.doc, cv_texto: ultimo.texto_cv, titulo: v.titulo, vacante: v.descripcion, codigo: leerCodigo() }));
    tipoDoc = b.dataset.doc;
    $('#texto-doc').value = d.contenido;
    $('#documento').hidden = false;
    aviso.textContent = 'Listo.';
  } catch (e) {
    aviso.textContent = e.message + ' ';
    if (e.pago) {
      const a = nodo('a', 'Ver el pase');
      a.href = '/precios';
      a.target = '_blank';
      aviso.append(a);
    }
  }
  botonesDoc.forEach((x) => { x.disabled = false; });
}));
$('#copiar').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText($('#texto-doc').value); $('#aviso-doc').textContent = 'Copiado.'; } catch { $('#texto-doc').select(); }
});
$('#descargar').addEventListener('click', () => {
  const a = nodo('a');
  a.href = URL.createObjectURL(new Blob([$('#texto-doc').value], { type: 'text/plain;charset=utf-8' }));
  a.download = { cv: 'cv-mejorado.txt', carta: 'carta-de-presentacion.txt', linkedin: 'acerca-de-linkedin.txt' }[tipoDoc];
  a.click();
  URL.revokeObjectURL(a.href);
});
