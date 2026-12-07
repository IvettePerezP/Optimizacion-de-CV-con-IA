const forma = $('#datos');
const hoja = $('#hoja');
const CLAVE = 'mimatucv-borrador';
const CAMPOS = {
  experiencia: ['Experiencia', [['que', 'Puesto'], ['donde', 'Empresa'], ['cuando', 'Fechas', 'Ene 2024 – actualidad'], ['detalle', 'Qué hiciste y qué lograste (un punto por línea)']]],
  educacion: ['Estudios', [['que', 'Carrera o curso'], ['donde', 'Escuela'], ['cuando', 'Fechas', '2021 – 2024']]],
  proyectos: ['Proyecto, curso o certificación', [['que', 'Nombre'], ['donde', 'Escuela, empresa o enlace'], ['cuando', 'Fecha', '2026'], ['detalle', 'Qué hiciste o aprendiste (un punto por línea)']]],
};

// Cambia el texto de un campo con IA y deja volver al original.
async function conIa(boton, campo, datos) {
  const aviso = boton.nextElementSibling;
  boton.disabled = true;
  aviso.textContent = 'Escribiendo…';
  try {
    const antes = campo.value;
    campo.value = await escribir(datos);
    pintar();
    aviso.textContent = 'Listo. Revisa que todo sea verdad. ';
    const volver = nodo('button', 'Volver a mi texto', 'texto');
    volver.type = 'button';
    volver.onclick = () => { campo.value = antes; aviso.textContent = ''; pintar(); };
    aviso.append(volver);
  } catch (e) { avisarError(aviso, e); }
  boton.disabled = false;
}
const nuevoAviso = () => { const p = nodo('p', null, 'aviso'); p.setAttribute('role', 'status'); return p; };

function agregar(tipo, valores = {}) {
  const [titulo, campos] = CAMPOS[tipo];
  const caja = nodo('fieldset');
  caja.append(nodo('legend', titulo));
  campos.forEach(([clave, texto, ejemplo]) => {
    const etiqueta = nodo('label', texto);
    const campo = nodo(clave === 'detalle' ? 'textarea' : 'input');
    if (clave === 'detalle') campo.rows = 4;
    campo.dataset.campo = clave;
    campo.placeholder = ejemplo || '';
    campo.value = valores[clave] || '';
    etiqueta.append(campo);
    caja.append(etiqueta);
    if (clave === 'detalle') {
      const mejorar = nodo('button', 'Mejorar redacción con IA', 'texto');
      mejorar.type = 'button';
      mejorar.onclick = () => conIa(mejorar, campo, { tipo: 'puntos', cv_texto: campo.value, titulo: caja.querySelector('[data-campo=que]').value });
      caja.append(mejorar, nuevoAviso());
    }
  });
  const quitar = nodo('button', 'Quitar', 'texto');
  quitar.type = 'button';
  quitar.onclick = () => { caja.remove(); pintar(); };
  caja.append(quitar);
  $('#' + tipo).append(caja);
}

const ORDEN = [['experiencia', 'Experiencia'], ['educacion', 'Educación'], ['proyectos', 'Proyectos y cursos']];
const ORDEN_HARVARD = [ORDEN[1], ORDEN[0], ORDEN[2]];

function leer() {
  const d = Object.fromEntries(new FormData(forma));
  for (const tipo of Object.keys(CAMPOS)) {
    d[tipo] = [...$('#' + tipo).children].map((c) => Object.fromEntries([...c.querySelectorAll('[data-campo]')].map((i) => [i.dataset.campo, i.value.trim()])));
  }
  return d;
}

function pintar() {
  const d = leer();
  try { localStorage.setItem(CLAVE, JSON.stringify(d)); } catch { /* sin almacenamiento */ }
  hoja.className = 'hoja ' + d.plantilla;
  hoja.replaceChildren(nodo('h2', d.nombre || 'Tu nombre'));
  if (d.puesto) hoja.append(nodo('p', d.puesto, 'puesto'));
  const contacto = [d.correo, d.telefono, d.ciudad, d.enlace].filter(Boolean).join(' | ');
  hoja.append(nodo('p', contacto || 'Tu correo | tu teléfono | tu ciudad', contacto ? 'contacto' : 'contacto vacio'));
  const seccion = (titulo, ...hijos) => hoja.append(nodo('h3', titulo), ...hijos);
  if (d.perfil) seccion('Perfil', nodo('p', d.perfil));
  for (const [tipo, titulo] of (d.plantilla === 'harvard' ? ORDEN_HARVARD : ORDEN)) {
    const llenos = d[tipo].filter((x) => x.que || x.donde);
    if (!llenos.length) continue;
    seccion(titulo, ...llenos.map((x) => {
      const caja = nodo('div', null, 'entrada-cv');
      caja.append(nodo('h4', [x.que, x.donde].filter(Boolean).join(', ')));
      if (x.cuando) caja.append(nodo('p', x.cuando, 'fechas'));
      const puntos = (x.detalle || '').split('\n').map((l) => l.replace(/^[\s•*-]+/, '')).filter(Boolean);
      if (puntos.length) { const ul = nodo('ul'); ul.append(...puntos.map((p) => nodo('li', p))); caja.append(ul); }
      return caja;
    }));
  }
  if (d.habilidades) seccion('Habilidades', nodo('p', d.habilidades));
  if (d.idiomas) seccion('Idiomas', nodo('p', d.idiomas));
}

let guardado = {};
try { guardado = JSON.parse(localStorage.getItem(CLAVE)) || {}; } catch { /* borrador dañado */ }
for (const [k, v] of Object.entries(guardado)) if (typeof v === 'string' && forma.elements[k]) forma.elements[k].value = v;
for (const tipo of Object.keys(CAMPOS)) (guardado[tipo]?.length ? guardado[tipo] : tipo === 'proyectos' ? [] : [{}]).forEach((v) => agregar(tipo, v));
forma.addEventListener('input', pintar);
forma.addEventListener('submit', (e) => e.preventDefault());
document.querySelectorAll('[data-agregar]').forEach((b) => b.addEventListener('click', () => agregar(b.dataset.agregar)));
$('#guardar').addEventListener('click', async () => {
  // En el celular el PDF se descarga directo; en computadora se usa la ventana de impresión.
  if (matchMedia('(pointer:coarse)').matches) {
    if (!tieneNombre()) return;
    $('#aviso').textContent = 'Creando tu PDF…';
    try {
      await bajar('pdf', { lineas: lineasCv(), plantilla: leer().plantilla }, 'CV ' + forma.elements.nombre.value.trim());
      $('#aviso').textContent = 'Listo.';
    } catch (e) { $('#aviso').textContent = e.message; }
    return;
  }
  const titulo = document.title;
  document.title = 'CV ' + (forma.elements.nombre.value || 'MimaTuCV');
  print();
  document.title = titulo;
});
$('#borrar').addEventListener('click', () => {
  if (!confirm('¿Borrar todo lo que escribiste?')) return;
  try { localStorage.removeItem(CLAVE); sessionStorage.removeItem('mimatucv-texto'); } catch { /* sin almacenamiento */ }
  forma.reset();
  for (const tipo of Object.keys(CAMPOS)) { $('#' + tipo).replaceChildren(); if (tipo !== 'proyectos') agregar(tipo); }
  pintar();
});
pintar();

// ---------- Word, IA y revisión ----------
const ESTILOS = { H2: 'titulo', H3: 'seccion', H4: 'subtitulo', LI: 'punto' };
const lineasCv = () => [...hoja.querySelectorAll('h2,h3,h4,p:not(.vacio),li')].map((n) => [ESTILOS[n.tagName] || n.className || 'texto', n.textContent]);
// Sin nombre ni contacto: es lo único que se manda a la IA desde aquí.
const sinContacto = () => [...hoja.querySelectorAll('h3,h4,p:not(.contacto),li')].map((n) => n.textContent).join('\n');
const tieneNombre = () => {
  if (forma.elements.nombre.value.trim()) return true;
  $('#aviso').textContent = 'Escribe al menos tu nombre.';
  forma.elements.nombre.focus();
  return false;
};

$('#word').addEventListener('click', () => {
  if (!tieneNombre()) return;
  $('#aviso').textContent = '';
  bajarWord(lineasCv(), 'CV ' + forma.elements.nombre.value.trim()).catch((e) => { $('#aviso').textContent = e.message; });
});
document.querySelectorAll('[data-ir]').forEach((b) => b.addEventListener('click', () => {
  if (!tieneNombre()) return;
  try { sessionStorage.setItem('mimatucv-texto', lineasCv().map(([e, t]) => (e === 'punto' ? '• ' : '') + t).join('\n')); } catch { /* sin almacenamiento */ }
  location.href = b.dataset.ir;
}));

$('#ia-perfil').after(nuevoAviso());
$('#ia-perfil').addEventListener('click', (e) => conIa(e.target, forma.elements.perfil, { tipo: 'perfil', cv_texto: sinContacto(), titulo: forma.elements.puesto.value }));
$('#ia-habilidades').after(nuevoAviso());
$('#ia-habilidades').addEventListener('click', async (e) => {
  const aviso = e.target.nextElementSibling;
  const puesto = forma.elements.puesto.value.trim();
  if (!puesto) { aviso.textContent = 'Primero escribe el puesto que buscas.'; forma.elements.puesto.focus(); return; }
  e.target.disabled = true;
  aviso.textContent = 'Buscando ideas…';
  try {
    const lista = (await escribir({ tipo: 'habilidades', cv_texto: puesto, titulo: puesto })).split(/[,\n]/).map((h) => h.replace(/^[\s•*\d.)-]+|[\s.]+$/g, '')).filter(Boolean).slice(0, 14);
    $('#sugeridas .botones').replaceChildren(...lista.map((h) => {
      const b = nodo('button', h, 'boton chico');
      b.type = 'button';
      b.onclick = () => {
        const campo = forma.elements.habilidades;
        campo.value = [campo.value.trim().replace(/,$/, ''), h].filter(Boolean).join(', ');
        b.remove();
        pintar();
      };
      return b;
    }));
    $('#sugeridas').hidden = false;
    aviso.textContent = '';
  } catch (error) { avisarError(aviso, error); }
  e.target.disabled = false;
});
