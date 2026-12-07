const MAX_VACANTES = 5;
const CV_CREADO = 'mimatucv-texto';
const entrada = $('#cv');
let ultimo = null;

activarSoltar(entrada);
let creado = '';
try { creado = sessionStorage.getItem(CV_CREADO) || ''; } catch { /* sin almacenamiento */ }
function usarCreado(si) {
  if (!si) creado = '';
  $('#soltar').hidden = si;
  $('#cv-creado').hidden = !si;
  entrada.required = !si;
}
usarCreado(Boolean(creado));
$('#otro-cv').addEventListener('click', () => {
  try { sessionStorage.removeItem(CV_CREADO); } catch { /* sin almacenamiento */ }
  usarCreado(false);
});

function agregarVacante() {
  const n = $('#vacantes').children.length + 1;
  $('#vacantes').append(crearVacante(n));
  $('#otra').hidden = n >= MAX_VACANTES;
}
$('#otra').addEventListener('click', agregarVacante);
agregarVacante();
// Enlace que comparte una empresa: /soy-apto#vacante=https://…
const compartida = new URLSearchParams(location.hash.slice(1)).get('vacante') || '';
if (/^https?:\/\//.test(compartida)) $('[data-url]').value = compartida;

// Vacante que llega desde «Compartir» en Android
const compartido = new URLSearchParams(location.search);
if (['enlace', 'texto', 'titulo'].some((c) => compartido.get(c))) {
  const texto = compartido.get('texto') || '';
  const enlace = `${compartido.get('enlace') || ''} ${texto}`.match(/https?:\/\/\S+/)?.[0];
  const caja = $('#vacantes').firstElementChild;
  if (enlace) {
    caja.querySelector('[data-url]').value = enlace;
    caja.querySelector('.aviso').textContent = 'Recibimos el enlace. Toca «Leer enlace».';
  } else {
    caja.querySelector('[name=vacante_titulo]').value = compartido.get('titulo') || '';
    caja.querySelector('textarea').value = texto;
  }
  history.replaceState(null, '', location.pathname);
}

$('#forma').addEventListener('submit', async (e) => {
  e.preventDefault();
  const forma = e.target;
  const boton = $('#revisar');
  boton.disabled = true;
  $('#aviso').textContent = 'Revisando tu CV…';
  try {
    if (!creado && entrada.files[0].size > 4_000_000) throw new Error('El archivo pesa más de 4 MB. Guárdalo en un tamaño menor.');
    await prepararVacantes();
    const datos = new FormData(forma);
    if (creado) { datos.delete('cv'); datos.set('cv_texto', creado); }
    if ('obligatoria' in $('#vacantes').dataset && !datos.getAll('vacante_desc').some((d) => d.trim())) throw new Error('Agrega la vacante: pega el enlace, o escribe el título y la descripción.');
    ultimo = await pedir('/analizar', { body: datos });
    mostrar(ultimo, forma.elements.ia.checked);
    $('#aviso').textContent = '';
  } catch (error) { $('#aviso').textContent = error.message; }
  boton.disabled = false;
});

// ---------- ¿Soy apto? ----------
const VALOR = { si: 1, parcial: 0.5, no: 0 };
const EN_CV = { si: 'Está en tu CV', parcial: 'Tu CV lo dice a medias', no: 'No aparece en tu CV' };
const RESPUESTAS = [['si', 'Sí'], ['parcial', 'A medias'], ['no', 'No']];

function porcentaje(requisitos, estado) {
  const peso = (r) => (r.indispensable ? 2 : 1);
  const total = requisitos.reduce((s, r) => s + peso(r), 0);
  return Math.round(100 * requisitos.reduce((s, r) => s + peso(r) * VALOR[estado(r)], 0) / total);
}
const estadoPersona = (r) => r.respuesta || r.estado;

function veredicto(v) {
  const pct = porcentaje(v.requisitos, estadoPersona);
  const faltan = v.requisitos.filter((r) => r.indispensable && estadoPersona(r) === 'no').length;
  if (pct >= 75 && !faltan) return ['bien', 'Sí eres apto: postúlate', 'Cumples todo lo indispensable, completo o en parte.'];
  if (pct >= 50) return ['medio', 'Eres apto en parte', faltan ? `Te ${faltan === 1 ? 'falta 1 requisito indispensable' : `faltan ${faltan} requisitos indispensables`}. Postúlate solo si puedes resolverlo pronto.` : 'Cumples varias cosas a medias. Postúlate y explica cómo las resolverías.'];
  return ['mal', 'Todavía no eres apto', 'Te falta buena parte de lo que piden. Úsala como guía de lo que conviene aprender.'];
}

function pintarVacante(v, i) {
  const caja = nodo('article', null, 'vacante');
  caja.append(nodo('h3', v.titulo));
  if (!v.requisitos.length) {
    caja.append(nodo('p', 'No encontramos requisitos en esta descripción. Pega la parte donde dice qué piden.'));
    return caja;
  }
  const resumen = nodo('div', null, 'veredicto');
  resumen.setAttribute('role', 'status');
  const lista = nodo('ul', null, 'requisitos');
  const plan = nodo('div');

  function actualizar() {
    const pendientes = v.requisitos.filter((r) => r.estado !== 'si' && !r.respuesta).length;
    const [clase, titulo, detalle] = pendientes
      ? ['pendiente', pendientes === 1 ? 'Responde 1 pregunta para saber si eres apto' : `Responde ${pendientes} preguntas para saber si eres apto`, 'Que algo no esté en tu CV no significa que no lo tengas.']
      : veredicto(v);
    resumen.className = 'veredicto ' + clase;
    const cifra = (valor, texto) => { const p = nodo('p', null, 'cifra'); p.append(nodo('strong', valor + ' %'), ' ' + texto); return p; };
    resumen.replaceChildren(nodo('b', titulo), nodo('p', detalle), cifra(porcentaje(v.requisitos, (r) => r.estado), 'demuestra tu CV'));
    if (!pendientes) resumen.append(cifra(porcentaje(v.requisitos, estadoPersona), 'cumples tú'));

    const bloque = (tituloBloque, filtro) => {
      const textos = v.requisitos.filter(filtro).map((r) => nodo('li', r.texto));
      if (!textos.length) return [];
      const ul = nodo('ul');
      ul.append(...textos);
      return [nodo('h4', tituloBloque), ul];
    };
    plan.replaceChildren(
      ...bloque('Lo tienes, pero falta en tu CV: agrégalo', (r) => r.estado !== 'si' && r.respuesta === 'si'),
      ...bloque('Refuérzalo antes de la entrevista', (r) => r.respuesta === 'parcial'),
      ...bloque('Te falta', (r) => r.respuesta === 'no'),
    );
  }

  v.requisitos.forEach((r, j) => {
    const li = nodo('li');
    const texto = nodo('p');
    texto.append(nodo('b', r.texto), ' ', nodo('span', r.indispensable ? 'Indispensable' : 'Deseable', 'etiqueta'));
    li.append(texto, nodo('p', EN_CV[r.estado] + (r.evidencia ? `: «${r.evidencia}»` : ''), 'estado ' + r.estado));
    if (r.estado !== 'si') {
      const grupo = nodo('fieldset', null, 'respuesta');
      grupo.append(nodo('legend', '¿Lo cumples?'));
      RESPUESTAS.forEach(([valor, nombre]) => {
        const opcion = nodo('label');
        const radio = nodo('input');
        Object.assign(radio, { type: 'radio', name: `r${i}-${j}`, value: valor });
        radio.addEventListener('change', () => { r.respuesta = valor; actualizar(); });
        opcion.append(radio, nombre);
        grupo.append(opcion);
      });
      li.append(grupo);
    }
    lista.append(li);
  });
  actualizar();
  caja.append(resumen, lista, plan);
  if (v.faltantes.length) caja.append(nodo('p', `Palabras de la vacante que no están en tu CV: ${v.faltantes.join(', ')}. Agrega solo las que sí dominas.`));
  return caja;
}

function mostrar(d, pidioIa) {
  pintarDiagnostico(d, 'No encontramos fallas en las reglas básicas. Compara tu CV con una vacante para afinarlo.');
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
  $('#lista-vacantes').replaceChildren(...d.vacantes.map(pintarVacante));
  $('#para-vacante').hidden = d.vacantes.length < 2;
  $('#vacante-doc').replaceChildren(...d.vacantes.map((v, i) => new Option(v.titulo, i)));
  mostrarResultados();
}

activarDocumentos(() => {
  const v = ultimo.vacantes[$('#vacante-doc').value || 0] || { requisitos: [] };
  return {
    cv_texto: ultimo.texto_cv, titulo: v.titulo, vacante: v.descripcion,
    confirmado: v.requisitos.filter((r) => r.respuesta === 'si').map((r) => r.texto).join('; '),
  };
});
