# MimaTuCV

Revisa tu CV en PDF o DOCX, le da un puntaje de 0 a 100, lo compara con vacantes y ayuda a crear uno que los sistemas ATS puedan leer.

**Sitio:** https://mimatucv.vercel.app

Nació como mi proyecto de titulación de Ingeniería en Mecatrónica en la UTSV: **Análisis de Compatibilidad Semántica y Optimización de Perfiles Técnicos usando IA**.

## Qué hace

- **Diagnóstico:** puntaje en ATS, claridad, impacto, enfoque y legibilidad, con las mejoras que más lo suben. Usa reglas fijas, así que el mismo CV siempre recibe el mismo puntaje.
- **¿Soy apto?:** lee la vacante por enlace o texto, separa sus requisitos y muestra qué demuestra el CV, qué cumple la persona y qué le falta. Hasta 5 vacantes.
- **LinkedIn:** puntaje del perfil con el PDF que exporta LinkedIn o con texto pegado. No visita linkedin.com.
- **IA opcional (Gemini):** nivel, puestos sugeridos, consejos, CV mejorado, carta, preguntas de entrevista, titulares y «Acerca de» para LinkedIn.
- **Creador de CV:** cuatro plantillas de una columna que se guardan como PDF o Word. El borrador se queda en el navegador.
- **App para iPhone y Android:** es una PWA que se instala desde https://mimatucv.vercel.app/app. Abre sin internet y, en Android, recibe vacantes desde «Compartir».
- **Guías, blog, habilidades por oficio y documentos laborales:** textos propios, con práctica de entrevista.
- **Estadísticas en vivo y quejas con folio:** opcionales, con Upstash Redis.
- **Servidor MCP:** `/mcp`, para usar las herramientas desde asistentes de IA.
- **Pase de pago opcional:** Checkout Pro de Mercado Pago.

## Instalación

```bash
git clone https://github.com/IvettePerezP/Optimizacion-de-CV-con-IA.git
cd Optimizacion-de-CV-con-IA
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # En Windows: copy .env.example .env
python -m Herramientas_Extra.api.app
```

Abre http://localhost:5000. Las variables están explicadas en `.env.example`. Sin ninguna clave, el diagnóstico, la comparación y las plantillas funcionan.

## Estructura

- `Herramientas_Extra/api/app.py`: rutas, lectura de archivos e IA
- `Herramientas_Extra/api/diagnostico.py`: reglas del puntaje
- `Herramientas_Extra/api/aptitud.py`: requisitos de la vacante contra el CV
- `Herramientas_Extra/api/linkedin.py`: revisión del perfil de LinkedIn
- `Herramientas_Extra/api/archivo_pdf.py`: PDF del CV para el celular
- `Herramientas_Extra/api/pagos.py`: Mercado Pago
- `Herramientas_Extra/api/contenido.py`, `guias.py`, `blog.py` y `plantillas.py`: textos
- `Herramientas_Extra/api/almacen.py`: estadísticas y quejas en Redis
- `Herramientas_Extra/api/mcp.py`: servidor MCP
- `templates/sitio/` y `static/`: interfaz
- `server.ts`, `templates/index.html` y `templates/editor.html`: versión anterior en Node.js

## Licencia

Required Notice: Copyright 2026 Ivette Pérez Pérez (https://mimatucv.vercel.app)

Desde el 7 de diciembre de 2026, el código usa la licencia [PolyForm Noncommercial 1.0.0](LICENSE): puedes verlo, probarlo y adaptarlo para fines no comerciales. Para uso comercial, [escríbeme por LinkedIn](https://www.linkedin.com/in/ivetteperez1/). Las versiones anteriores se publicaron con licencia MIT.

La fuente Bricolage Grotesque usa la [SIL Open Font License](static/bricolage-OFL.txt).
