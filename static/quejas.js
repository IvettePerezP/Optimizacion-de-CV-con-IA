const queja = $('#queja');
const pedido = new URLSearchParams(location.search).get('tipo');
if ([...queja.elements.tipo.options].some((o) => o.value === pedido)) queja.elements.tipo.value = pedido;
queja.addEventListener('submit', async (e) => {
  e.preventDefault();
  const boton = queja.querySelector('button');
  boton.disabled = true;
  $('#aviso').textContent = 'Enviando…';
  try {
    const { folio } = await pedir('/quejas/enviar', json(Object.fromEntries(new FormData(queja))));
    queja.reset();
    $('#consulta').elements.folio.value = folio;
    $('#aviso').textContent = `Recibido. Tu folio es ${folio}. Guárdalo: es la única forma de ver la respuesta.`;
  } catch (error) { $('#aviso').textContent = error.message; }
  boton.disabled = false;
});
$('#consulta').addEventListener('submit', async (e) => {
  e.preventDefault();
  $('#estado').textContent = 'Buscando…';
  try {
    const d = await pedir('/quejas/consultar', json({ folio: e.target.elements.folio.value }));
    $('#estado').textContent = `${d.tipo}, enviada el ${d.fecha}. ` + (d.respuesta ? `Respuesta: ${d.respuesta}` : 'Todavía no hay respuesta.');
  } catch (error) { $('#estado').textContent = error.message; }
});
