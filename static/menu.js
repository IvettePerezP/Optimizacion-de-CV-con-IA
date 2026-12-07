// Cierra el menú abierto al tocar afuera, con Escape o al elegir una opción.
{
  const menus = [...document.querySelectorAll('.menu')];
  const cerrar = (salvo) => menus.forEach((m) => { if (m !== salvo) m.open = false; });
  document.addEventListener('click', (e) => cerrar(e.target.closest('.menu a') ? null : e.target.closest('.menu')));
  document.addEventListener('keydown', (e) => {
    const abierto = menus.find((m) => m.open);
    if (e.key === 'Escape' && abierto) { abierto.open = false; abierto.querySelector('summary').focus(); }
  });
}
