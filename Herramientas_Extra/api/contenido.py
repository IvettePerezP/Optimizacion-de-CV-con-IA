"""Textos del sitio: preguntas frecuentes y guías."""

PREGUNTAS = [
    ("¿Qué es MimaTuCV?",
     "Es una herramienta en línea que revisa tu CV, le da un puntaje de 0 a 100 y te dice qué cambiar. También lo compara con vacantes y tiene plantillas para crear uno desde cero."),
    ("¿Qué es un sistema ATS?",
     "Es el programa con el que las empresas reciben, guardan y buscan currículums. Si no puede leer tu archivo, a la persona que recluta le cuesta más encontrarte."),
    ("¿Cómo se calcula el puntaje?",
     "Con reglas fijas en cinco áreas: ATS (25 %), impacto (25 %), claridad (20 %), enfoque (15 %) y legibilidad (15 %). El mismo CV siempre recibe el mismo puntaje. Es una orientación, no una garantía de contratación."),
    ("¿Qué archivos acepta?",
     "PDF y DOCX de hasta 4 MB. Si tu CV es una foto o un escaneo, expórtalo primero desde Word o Google Docs."),
    ("¿Guardan mi CV?",
     "No. El archivo se lee en memoria y se descarta. Si activas los consejos con IA, el texto se envía a Google Gemini sin tu correo ni tu teléfono. Las plantillas se llenan en tu navegador."),
    ("¿La IA inventa experiencia?",
     "Le pedimos que use solo lo que dice tu CV y que marque los datos que faltan. Aun así puede equivocarse, así que revisa cada documento antes de enviarlo."),
]

GUIAS = {
    "cv-para-ats": {
        "titulo": "Cómo hacer un CV que los ATS puedan leer",
        "descripcion": "Formato, secciones y palabras clave, sin trucos.",
        "respuesta": "Usa una sola columna, títulos comunes como «Experiencia» y «Educación», texto que se pueda seleccionar y las palabras de la vacante que de verdad describen lo que sabes hacer.",
        "secciones": [
            ("Qué hace un ATS", ["Un ATS guarda tu CV, separa tus datos y permite buscarte por palabras. Cada empresa lo configura distinto: algunas usan preguntas que descartan, otras solo ordenan o buscan. No existe un puntaje universal."]),
            ("Formato que se lee bien", ["Una columna, sin tablas ni cuadros de texto.", "Correo y teléfono en el cuerpo, no en el encabezado de Word.", "Fechas con mes y año, siempre con el mismo formato.", "PDF exportado desde Word o Google Docs. Si la vacante pide DOCX, manda DOCX."]),
            ("Palabras clave, con honestidad", ["Lee la vacante y subraya herramientas, certificaciones y tareas. Si las dominas, escríbelas igual que ahí. Si no, déjalas fuera: en la entrevista te van a preguntar."]),
            ("Una prueba de un minuto", ["Abre tu PDF, selecciona todo, cópialo y pégalo en un bloc de notas. Si sale en desorden o no sale nada, un ATS puede tener el mismo problema."]),
        ],
    },
    "cv-sin-experiencia": {
        "titulo": "Cómo hacer un CV sin experiencia laboral",
        "descripcion": "Qué poner cuando buscas tu primer empleo.",
        "respuesta": "Pon primero tu perfil y tus estudios, y usa proyectos escolares, servicio social, prácticas y trabajos informales como experiencia. Describe lo que hiciste y qué resultado dio.",
        "secciones": [
            ("Qué cuenta como experiencia", ["Prácticas, estadías y servicio social.", "Proyectos de la escuela con un resultado que puedas enseñar.", "Trabajo en un negocio familiar o por tu cuenta.", "Voluntariado o eventos que organizaste."]),
            ("Cómo escribirlo", ["Di qué hiciste, con qué y para qué. En lugar de «proyecto de inventario», escribe: «Desarrollé en Python un inventario para el laboratorio que registra cada préstamo»."]),
            ("Orden recomendado", ["Nombre y contacto.", "Perfil de 2 o 3 líneas con el puesto que buscas.", "Educación.", "Proyectos y prácticas.", "Habilidades e idiomas con tu nivel real."]),
            ("Qué quitar", ["Deja fuera tu CURP, estado civil, dirección completa y referencias. Compártelos solo cuando una empresa que ya verificaste los necesite."]),
        ],
    },
}
