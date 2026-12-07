const $ = (s) => document.querySelector(s);
const forma = $('#datos');
const hoja = $('#hoja');
const CLAVE = 'mimatucv-borrador';
const CAMPOS = {
  experiencia: ['Experiencia', [['que', 'Puesto'], ['donde', 'Empresa'], ['cuando', 'Fechas', 'Ene 2024 – actualidad'], ['detalle', 'Qué hiciste y qué lograste (un punto por línea)']]],
  educacion: ['Estudios', [['que', 'Carrera o curso'], ['donde', 'Escuela'], ['cuando', 'Fechas', '2021 – 2024']]],
};
const nodo = (etiqueta, texto, clase) => {
  const n = document.createElement(etiqueta);
  if (texto) n.textContent = texto;
  if (clase) n.className = clase;
  return n;
};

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
  });
  const quitar = nodo('button', 'Quitar', 'texto');
  quitar.type = 'button';
  quitar.onclick = () => { caja.remove(); pintar(); };
  caja.append(quitar);
  $('#' + tipo).append(caja);
}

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
  hoja.append(nodo('p', [d.correo, d.telefono, d.ciudad, d.enlace].filter(Boolean).join(' | ') || 'Tu correo | tu teléfono | tu ciudad', 'contacto'));
  const seccion = (titulo, ...hijos) => hoja.append(nodo('h3', titulo), ...hijos);
  if (d.perfil) seccion('Perfil', nodo('p', d.perfil));
  for (const [tipo, titulo] of [['experiencia', 'Experiencia'], ['educacion', 'Educación']]) {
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
for (const tipo of Object.keys(CAMPOS)) (guardado[tipo]?.length ? guardado[tipo] : [{}]).forEach((v) => agregar(tipo, v));
forma.addEventListener('input', pintar);
forma.addEventListener('submit', (e) => e.preventDefault());
document.querySelectorAll('[data-agregar]').forEach((b) => b.addEventListener('click', () => agregar(b.dataset.agregar)));
$('#guardar').addEventListener('click', () => {
  const titulo = document.title;
  document.title = 'CV ' + (forma.elements.nombre.value || 'MimaTuCV');
  print();
  document.title = titulo;
});
$('#borrar').addEventListener('click', () => {
  if (!confirm('¿Borrar todo lo que escribiste?')) return;
  try { localStorage.removeItem(CLAVE); } catch { /* sin almacenamiento */ }
  forma.reset();
  for (const tipo of Object.keys(CAMPOS)) { $('#' + tipo).replaceChildren(); agregar(tipo); }
  pintar();
});
pintar();
