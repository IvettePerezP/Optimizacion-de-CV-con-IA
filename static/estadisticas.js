const numero = new Intl.NumberFormat('es-MX');
const barra = (valor, maximo) => Object.assign(document.createElement('progress'), { max: maximo || 1, value: valor });
async function actualizar() {
  if (document.hidden) return;
  try {
    const r = await fetch('/estadisticas/datos');
    if (!r.ok) throw new Error();
    const d = await r.json();
    document.querySelectorAll('[data-total]').forEach((n) => { n.textContent = numero.format(d.totales[n.dataset.total]); });
    const maximo = Math.max(...d.dias.map((x) => x.usos));
    $('#dias tbody').replaceChildren(...d.dias.map((x) => {
      const fila = nodo('tr');
      const dia = nodo('th', new Date(x.fecha + 'T12:00').toLocaleDateString('es-MX', { day: 'numeric', month: 'short' }));
      dia.scope = 'row';
      const celda = nodo('td');
      celda.append(barra(x.usos, maximo), ' ' + numero.format(x.usos));
      fila.append(dia, celda);
      return fila;
    }));
    $('#promedios').hidden = d.promedio === null;
    $('#pocos').hidden = d.promedio !== null;
    $('#promedio').textContent = d.promedio;
    $('#areas').replaceChildren(...Object.entries(d.areas).map(([nombre, valor]) => {
      const fila = nodo('label', nombre);
      fila.append(barra(valor, 100), nodo('b', valor));
      return fila;
    }));
    $('#fallas').replaceChildren(...d.fallas.map((f) => nodo('li', `${f.texto} (${f.porcentaje} % de los CV)`)));
    $('#contenido-estadisticas').hidden = false;
    $('#aviso').removeAttribute('role'); // que el lector de pantalla no lo repita cada 10 segundos
    $('#aviso').textContent = `Actualizado a las ${d.hora}, hora del centro de México.`;
  } catch { $('#aviso').textContent = 'No se pudieron cargar las estadísticas. Lo intentamos otra vez en 10 segundos.'; }
}
if ('activas' in $('#estadisticas').dataset) { actualizar(); setInterval(actualizar, 10_000); }
