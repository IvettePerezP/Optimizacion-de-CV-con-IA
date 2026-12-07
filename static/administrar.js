$('#entrar').addEventListener('submit', async (e) => {
  e.preventDefault();
  const clave = $('#clave').value;
  try {
    const { quejas } = await pedir('/administrar/lista', json({ clave }));
    $('#aviso').textContent = quejas.length ? `${quejas.filter((q) => !q.respuesta).length} sin responder.` : 'No hay quejas.';
    $('#lista').replaceChildren(...quejas.map((q) => {
      const caja = nodo('article', null, 'vacante');
      const texto = nodo('textarea');
      texto.value = q.respuesta;
      texto.rows = 3;
      const campo = nodo('label', 'Respuesta');
      campo.append(texto);
      const boton = nodo('button', 'Guardar respuesta', 'boton chico');
      const aviso = nodo('p', null, 'aviso');
      boton.addEventListener('click', async () => {
        try { await pedir('/administrar/responder', json({ clave, folio: q.folio, respuesta: texto.value })); aviso.textContent = 'Guardada.'; } catch (error) { aviso.textContent = error.message; }
      });
      caja.append(nodo('h3', q.tipo), nodo('p', `${q.folio}, ${q.fecha}${q.contacto ? `, ${q.contacto}` : ''}`), nodo('p', q.mensaje), campo, boton, aviso);
      return caja;
    }));
  } catch (error) { $('#aviso').textContent = error.message; }
});
