document.querySelector('#generar').addEventListener('submit', (e) => {
  e.preventDefault();
  const vacante = document.querySelector('#vacante').value.trim();
  const aviso = document.querySelector('#aviso');
  if (!/^https?:\/\//.test(vacante)) { aviso.textContent = 'Pega el enlace completo, con https://'; return; }
  const enlace = document.querySelector('#enlace');
  enlace.value = `${location.origin}/soy-apto#vacante=${encodeURIComponent(vacante)}`;
  document.querySelector('#resultado').hidden = false;
  enlace.select();
  aviso.textContent = 'Listo. Ábrelo una vez para comprobar que podemos leer tu vacante.';
});
