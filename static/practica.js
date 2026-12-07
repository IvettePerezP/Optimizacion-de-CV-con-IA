{
  const $ = (s) => document.querySelector(s);
  const todas = [...document.querySelectorAll('.preguntas dt')].map((dt) => [dt.textContent, dt.nextElementSibling.textContent]);
  let pendientes = [];
  let actual = null;
  $('#otra-pregunta').addEventListener('click', (e) => {
    if (!pendientes.length) pendientes = [...todas];
    actual = pendientes.splice(Math.floor(Math.random() * pendientes.length), 1)[0];
    $('#pregunta').textContent = actual[0].startsWith('…') ? 'Cuéntame de una vez que ' + actual[0].slice(1) : actual[0];
    $('#pregunta').classList.add('grande');
    $('#consejo').hidden = true;
    $('#ver-consejo').hidden = false;
    e.target.textContent = 'Otra pregunta';
  });
  $('#ver-consejo').addEventListener('click', () => { $('#consejo').textContent = actual[1]; $('#consejo').hidden = false; });
}
