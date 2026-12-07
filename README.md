# Optimizador de CV con IA

Proyecto de titulación de **Ingeniería en Mecatrónica** (UTSV). Audita currículums en PDF bajo criterios ATS, los compara con vacantes reales y sugiere puestos y mejoras con IA.

**Demo:** https://optimizacion-de-cv-con-ia.vercel.app

## Qué hace

- **Auditoría ATS:** revisa que el PDF tenga texto legible, datos de contacto y secciones estándar.
- **Compatibilidad con la vacante:** similitud de coseno sobre la frecuencia de palabras, con las palabras clave que faltan en el CV. Compara hasta 10 vacantes, por texto o URL.
- **Sugerencias con Gemini:** puestos compatibles y consejos de redacción.
- **Documentos:** carta de presentación y CV corregido para la primera vacante, en texto.

## Tecnologías

Python, Flask, pypdf, BeautifulSoup y la API de Gemini. Se despliega en Vercel (`vercel.json`) o Render (`render.yaml`).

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

Abre http://localhost:5000.

## Configuración

Pon tu clave de [Google AI Studio](https://aistudio.google.com/apikey) en `GEMINI_API_KEY`, dentro de `.env` o en las variables de entorno de Vercel o Render. Nunca la escribas en el código. Sin clave, la auditoría y la compatibilidad funcionan, pero no las sugerencias de IA.

## Estructura

- `Herramientas_Extra/api/app.py`: aplicación Flask (la que usa la demo).
- `templates/index.html`: interfaz.
- `server.ts`: versión alternativa en Node.js/Express.
- `Herramientas_Extra/Generador_de_cv.py`: genera 25 CV ficticios para pruebas (requiere `pip install faker`).

## Licencia

[MIT](LICENSE)
