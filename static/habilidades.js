const oficios = [...document.querySelectorAll('.oficio')];
const simple = (t) => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
async function copiar(texto, boton) {
  try {
    await navigator.clipboard.writeText(texto);
    const antes = boton.textContent;
    boton.textContent = 'Copiado';
    setTimeout(() => { boton.textContent = antes; }, 1500);
  } catch { $('#aviso').textContent = texto; }
}
$('#buscar').addEventListener('input', (e) => {
  const busca = simple(e.target.value.trim());
  oficios.forEach((o) => { o.hidden = !simple(o.textContent).includes(busca); });
  $('#aviso').textContent = oficios.every((o) => o.hidden) ? 'No encontramos ese oficio. Prueba con una herramienta, como Excel.' : '';
});
oficios.forEach((o) => {
  o.querySelector('[data-copiar-perfil]').addEventListener('click', (e) => copiar(o.querySelector('p').textContent, e.target));
  o.querySelector('[data-copiar-habilidades]').addEventListener('click', (e) => {
    const marcadas = [...o.querySelectorAll('input:checked')].map((i) => i.value);
    if (marcadas.length) copiar(marcadas.join(', '), e.target);
    else $('#aviso').textContent = 'Marca al menos una habilidad.';
  });
});
