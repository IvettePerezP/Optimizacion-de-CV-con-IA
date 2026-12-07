const $ = (s) => document.querySelector(s);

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


function activarSoltar(entrada, alElegir) {
  const original = $('#archivo').textContent;
  entrada.addEventListener('change', () => {
    $('#archivo').textContent = entrada.files[0]?.name || original;
    if (alElegir && entrada.files[0]) alElegir(entrada.files[0]);
  });
  ['dragover', 'dragleave', 'drop'].forEach((tipo) => $('#soltar').addEventListener(tipo, (e) => {
    e.preventDefault();
    $('#soltar').classList.toggle('encima', tipo === 'dragover');
    if (tipo === 'drop' && e.dataTransfer.files.length) {
      entrada.files = e.dataTransfer.files;
      entrada.dispatchEvent(new Event('change'));
    }
  }));
}

// ---------- Vacantes: por enlace, o con título y descripción ----------
function crearVacante(n) {
  const caja = nodo('fieldset');
  caja.innerHTML = `<legend>Vacante ${n}</legend>
    <label>Enlace de la vacante<input type="url" placeholder="https://" data-url></label>
    <button type="button" class="boton chico">Leer enlace</button>
    <p class="aviso" role="status"></p>
    <label>Título del puesto<input name="vacante_titulo" maxlength="200"></label>
    <label>Descripción<textarea name="vacante_desc" rows="5" maxlength="6000" placeholder="Pega aquí los requisitos"></textarea></label>`;
  const [url, titulo] = caja.querySelectorAll('input');
  const desc = caja.querySelector('textarea');
  const aviso = caja.querySelector('.aviso');
  let leida = '';
  let enCurso = null;
  const leer = () => {
    if (enCurso) return enCurso;
    if (!url.value.startsWith('http')) { aviso.textContent = 'Pega el enlace completo, con https://'; return Promise.resolve(); }
    aviso.textContent = 'Leyendo la vacante…';
    enCurso = pedir('/extraer_vacante', json({ url: url.value })).then((d) => {
      if (d.titulo) titulo.value = d.titulo;
      desc.value = d.descripcion;
      leida = url.value;
      aviso.textContent = 'Listo. Revisa que los requisitos estén completos.';
    }).catch((e) => { aviso.textContent = e.message; }).finally(() => { enCurso = null; });
    return enCurso;
  };
  caja.querySelector('button').addEventListener('click', leer);
  // Antes de enviar: lee el enlace pendiente y avisa si falta la descripción.
  caja.preparar = async () => {
    if (enCurso) await enCurso;
    else if (url.value && url.value !== leida && !desc.value.trim()) await leer();
    if ((url.value || titulo.value.trim()) && !desc.value.trim()) {
      caja.closest('details')?.setAttribute('open', '');
      desc.focus();
      throw new Error(`Falta la descripción de la vacante ${n}. Cópiala y pégala.`);
    }
  };
  return caja;
}
const prepararVacantes = async () => { for (const c of $('#vacantes').children) await c.preparar(); };

// ---------- Puntaje ----------
function pintarDiagnostico(d, sinFallas) {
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
  }) : [nodo('li', sinFallas)]));
}
function mostrarResultados() {
  $('#documento').hidden = true;
  $('#aviso-doc').textContent = '';
  $('#resultados').hidden = false;
  $('#resultados').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  $('#resultados').focus({ preventScroll: true });
}

// ---------- Textos con IA y Word ----------
function avisarError(aviso, e) {
  aviso.textContent = e.message + ' ';
  if (!e.pago) return;
  const a = nodo('a', 'Ver el pase');
  a.href = '/precios';
  a.target = '_blank';
  aviso.append(a);
}
async function escribir(datos) {
  return (await pedir('/generar_documento', json({ ...datos, codigo: leerCodigo() }))).contenido;
}
// Pide el archivo al servidor y lo guarda. En la app del iPhone abre el menú de compartir, porque ahí no hay descargas.
async function bajar(formato, datos, nombre) {
  let r;
  try { r = await fetch('/' + formato, { method: 'POST', ...json(datos) }); } catch { throw new Error('No hay conexión. Tu texto sigue aquí; descárgalo cuando vuelva el internet.'); }
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || 'No se pudo crear el archivo. Intenta de nuevo.');
  const blob = await r.blob();
  const archivo = new File([blob], `${nombre}.${formato === 'word' ? 'docx' : 'pdf'}`, { type: blob.type });
  if (navigator.standalone && navigator.canShare?.({ files: [archivo] })) {
    try { await navigator.share({ files: [archivo] }); return; } catch (e) { if (e.name === 'AbortError') return; }
  }
  const a = nodo('a');
  a.href = URL.createObjectURL(archivo);
  a.download = archivo.name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
const bajarWord = (lineas, nombre) => bajar('word', { lineas }, nombre);
const SECCION = /^(perfil|resumen|experiencia|educaci[oó]n|formaci[oó]n|habilidades|idiomas|proyectos|cursos|certificaciones)\b.{0,30}$/i;
const aLineas = (texto, tipo) => texto.split('\n').map((l) => l.trim()).filter(Boolean).map((l, i) => {
  if (/^[•*–-]\s*/.test(l)) return ['punto', l.replace(/^[•*–-]\s*/, '')];
  if (tipo === 'cv') return [i === 0 ? 'titulo' : SECCION.test(l) ? 'seccion' : 'texto', l];
  return [tipo === 'entrevista' && /^\d+[.)]/.test(l) ? 'subtitulo' : 'texto', l];
});
function activarDocumentos(reunir) {
  const botones = document.querySelectorAll('[data-doc]');
  const nombres = { cv: 'CV mejorado', carta: 'Carta de presentacion', entrevista: 'Preguntas de entrevista', linkedin: 'Acerca de LinkedIn', titular: 'Titulares LinkedIn' };
  const aviso = $('#aviso-doc');
  let tipo = '';
  botones.forEach((b) => b.addEventListener('click', async () => {
    botones.forEach((x) => { x.disabled = true; });
    aviso.textContent = 'Escribiendo…';
    try {
      $('#texto-doc').value = await escribir({ tipo: b.dataset.doc, ...reunir() });
      tipo = b.dataset.doc;
      $('#documento').hidden = false;
      aviso.textContent = 'Listo.';
    } catch (e) { avisarError(aviso, e); }
    botones.forEach((x) => { x.disabled = false; });
  }));
  $('#copiar').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('#texto-doc').value); aviso.textContent = 'Copiado.'; } catch { $('#texto-doc').select(); }
  });
  $('#descargar').addEventListener('click', () => bajarWord(aLineas($('#texto-doc').value, tipo), nombres[tipo]).catch((e) => { aviso.textContent = e.message; }));
}
