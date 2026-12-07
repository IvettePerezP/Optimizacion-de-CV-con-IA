const campos = $('#campos');
const lineas = [...document.querySelectorAll('[data-linea]')];
const etiqueta = (clave) => campos.elements[clave].closest('label').firstChild.textContent.toLowerCase();
function pintar() {
  lineas.forEach((p) => { p.textContent = p.dataset.linea.replace(/\{(\w+)\}/g, (_, c) => campos.elements[c].value.trim() || `[${etiqueta(c)}]`); });
}
campos.addEventListener('input', pintar);
campos.addEventListener('submit', (e) => e.preventDefault());
$('#word').addEventListener('click', () => {
  $('#aviso').textContent = '';
  bajarWord(lineas.map((p) => ['texto', p.textContent]), campos.dataset.nombre).catch((e) => { $('#aviso').textContent = e.message; });
});
$('#copiar').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText(lineas.map((p) => p.textContent).join('\n\n')); $('#aviso').textContent = 'Copiado.'; } catch { $('#aviso').textContent = 'Selecciona el texto de la vista previa para copiarlo.'; }
});
pintar();
