const forma = $('#forma-linkedin');
const CAMPOS_PERFIL = ['titular', 'acerca', 'experiencia', 'aptitudes'];
let perfil = {};

$('#vacantes').append(crearVacante(1));
activarSoltar($('#perfil'), async (archivo) => {
  const aviso = $('#aviso-pdf');
  if (archivo.size > 4_000_000) { aviso.textContent = 'El archivo pesa más de 4 MB.'; return; }
  aviso.textContent = 'Leyendo tu PDF…';
  const datos = new FormData();
  datos.append('perfil', archivo);
  try {
    const d = await pedir('/linkedin/leer', { body: datos });
    CAMPOS_PERFIL.forEach((c) => { forma.elements[c].value = d[c]; });
    aviso.textContent = 'Listo. Revisa que cada campo esté bien y completa lo que falte.';
  } catch (e) { aviso.textContent = e.message; }
});

forma.addEventListener('submit', async (e) => {
  e.preventDefault();
  $('#revisar').disabled = true;
  $('#aviso').textContent = 'Revisando tu perfil…';
  try {
    await prepararVacantes();
    const f = new FormData(forma);
    perfil = Object.fromEntries(CAMPOS_PERFIL.map((c) => [c, f.get(c)]));
    perfil.puesto = f.get('puesto').trim() || f.get('vacante_titulo').trim();
    perfil.vacante = f.get('vacante_desc');
    const d = await pedir('/linkedin/revisar', json({ ...perfil, extras: f.getAll('extras') }));
    pintarDiagnostico(d, 'No encontramos fallas en las reglas básicas.');
    $('#comparacion').hidden = !d.comparacion;
    if (d.comparacion) $('#palabras').textContent = `Tu perfil incluye ${d.comparacion.cobertura} % de las palabras clave.` + (d.comparacion.faltantes.length ? ` Faltan: ${d.comparacion.faltantes.join(', ')}. Agrega solo las que sí dominas.` : '');
    mostrarResultados();
    $('#aviso').textContent = '';
  } catch (error) { $('#aviso').textContent = error.message; }
  $('#revisar').disabled = false;
});

activarDocumentos(() => ({
  cv_texto: `Titular: ${perfil.titular}\nAcerca de: ${perfil.acerca}\nExperiencia:\n${perfil.experiencia}\nAptitudes: ${perfil.aptitudes}`,
  titulo: perfil.puesto, vacante: perfil.vacante,
}));
