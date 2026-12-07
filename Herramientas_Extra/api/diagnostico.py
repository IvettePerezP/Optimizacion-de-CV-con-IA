"""Diagnóstico del CV: puntaje de 0 a 100 con reglas fijas, sin IA.

El mismo CV siempre recibe el mismo puntaje. La IA solo agrega consejos.
"""
import math
import re
import unicodedata
from collections import Counter

STOPWORDS = set(
    "como para porque desde sobre entre tambien pero este esta estos estas esos esas unos unas "
    "ellos ellas nuestro nuestra nuestros nuestras todo toda todos todas cada cuando donde quien "
    "cual cuales hasta segun contra durante mediante ademas tener tiene tienen tengas hacer hace "
    "debe deben sera seran somos eres estar estan haber sido puede pueden buscamos buscando "
    "ofrecemos empresa puesto vacante trabajo trabajar empleo requisitos requerimos indispensable "
    "deseable minimo favor interesados enviar postularse anos manejo afin afines funciones actividades "
    "responsabilidades nivel avanzado intermedio basico experiencia conocimiento conocimientos sueldo "
    "salario prestaciones horario beneficios "
    "with this that from your will have their about work team role".split()
)
VERBOS = re.compile(
    r"\b(lider|dirig|coordin|desarroll|implement|optimic|optimiz|reduj|aument|increment|logr|cre[eo]\b"
    r"|disen|automatic|automatiz|gestion|mejor[eo]|construi|lanc|negoci|capacit|resolvi|administr"
    r"|program[eo]|instal[eo]|configur|analic|analiz|vendi|ahorr|aceler|led\b|built|launched|reduced"
    r"|increased|managed|developed|designed|improved)\w*"
)
LOGROS = re.compile(
    r"(?<!\d)\d{1,9}(?:[.,]\d{1,4})?\s{0,3}(?:%|por ciento)|[$€]\s*\d|\b\d{1,3}(?:[.,]\d{3}){0,4}\s{1,3}(?:personas|clientes|usuarios"
    r"|equipos|proyectos|horas|dias|semanas|alumnos|ventas|pedidos|sucursales|maquinas|reportes|people"
    r"|customers|users|projects|hours)\b"
)
FRASES_VACIAS = ("proactiv", "responsable de", "trabajo bajo presion", "ganas de aprender",
                 "facilidad de palabra", "encargado de", "encargada de")
SECCIONES = {
    "experiencia": r"experiencia|historial laboral|trayectoria|experience|employment",
    "educación": r"educacion|formacion|estudios|escolaridad|education",
    "habilidades": r"habilidades|competencias|aptitudes|conocimientos|skills",
    "perfil": r"perfil|resumen|sobre mi|acerca de mi|objetivo|extracto|summary|profile",
}
CORREO = re.compile(r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,5}")
TELEFONO = re.compile(
    r"(?<![\w/])(?!(?:19|20)\d\d ?[-/ ] ?(?:19|20)\d\d)\+?\(?\d(?:[ ().-]{0,2}\d){9,13}(?!\w)"
)
ENLACE = re.compile(
    r"(?<![\w@.])(?:https?://|www\.|(?:[a-z]{2,3}\.)?(?:linkedin\.com|github\.com|gitlab\.com|behance\.net|instagram\.com"
    r"|facebook\.com)/|[\w-]{1,60}\.(?:github\.io|vercel\.app|netlify\.app))[^\s|,;<>\"'\\\[\]]{0,300}", re.I
)
# Palabras que indican que la línea es un título o un puesto, no el nombre de la persona
NO_ES_NOMBRE = re.compile(
    r"\b(curriculum|vitae|cv|datos|personales|contact\w*|top|perfil|resumen|experiencia|educacion|formacion|habilidades|skills"
    r"|ingenier\w*|tecnic\w*|licenciad\w*|desarrollador\w*|developer|engineer|manager|gerente|auxiliar|asistente|analista|analyst"
    r"|disenador\w*|designer|administra\w*|contador\w*|vendedor\w*|ventas|coordinador\w*|supervisor\w*|jefe|jefa|enfermer\w*"
    r"|medic\w*|docente|profesor\w*|maestr\w*|estudiante|practicante|operador\w*|chofer|cajer\w*|abogad\w*|arquitect\w*"
    r"|soporte|software|data|web|marketing|recursos|humanos|universidad|instituto|mexico|veracruz)\b"
)


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def tokenizar(texto):
    """Pares (forma sin acentos, forma original), para comparar sin perder la ortografía."""
    palabras = re.findall(r"[^\W\d_][\w+#.]*[\w+#]", unicodedata.normalize("NFC", texto).lower())
    pares = ((normalizar(p), p) for p in palabras)
    cortas = {"c#", "c++", "sql", "php", "aws", "sap", "plc", "css", "git", "ios", "crm", "erp", "seo", "api"}
    return [(n, p) for n, p in pares if (len(n) >= 4 or n in cortas) and n not in STOPWORDS]


def raiz(palabra):
    """Junta plurales y géneros: técnico, técnica y técnicos cuentan como la misma palabra."""
    return palabra.rstrip("s")[:-1][:7] if len(palabra) > 5 else palabra


def comparar(texto_cv, texto_vacante):
    """Similitud de coseno, cobertura de palabras clave y lista de las que faltan."""
    cv = Counter(n for n, _ in tokenizar(texto_cv))
    pares = tokenizar(texto_vacante)
    vacante = Counter(n for n, _ in pares)
    if not cv or not vacante:
        return {"similitud": 0, "cobertura": 0, "faltantes": []}
    producto = sum(cv[t] * vacante[t] for t in cv.keys() & vacante.keys())
    norma = math.sqrt(sum(v * v for v in cv.values())) * math.sqrt(sum(v * v for v in vacante.values()))
    original = dict(reversed(pares))
    clave = [t for t, _ in vacante.most_common(25)]
    raices = {raiz(t) for t in cv}
    faltantes = [original[t] for t in clave if raiz(t) not in raices]
    return {
        "similitud": round(100 * producto / norma),
        "cobertura": round(100 * (len(clave) - len(faltantes)) / len(clave)),
        "faltantes": faltantes[:10],
    }


def diagnosticar(texto, coberturas=()):
    plano = normalizar(texto)
    lineas = [linea.strip() for linea in texto.splitlines() if linea.strip()]
    palabras = len(plano.split())
    hay = {
        nombre: bool(re.search(rf"(?m)^[^\w\n]{{0,10}}(?:[\w ]{{0,25}} )?(?:{patron})\b.{{0,40}}$", plano))
        for nombre, patron in SECCIONES.items()
    }
    areas, acciones = {}, []

    def evaluar(area, reglas):
        total = 0
        for puntos, proporcion, accion in reglas:
            proporcion = min(1, max(0, float(proporcion)))
            total += puntos * proporcion
            if proporcion < 1 and accion:
                acciones.append((puntos * (1 - proporcion), area, accion))
        areas[area] = round(total)

    evaluar("ATS", [
        (25, palabras >= 60, "Tu archivo casi no tiene texto que se pueda leer. Expórtalo desde Word o Google Docs en lugar de escanearlo."),
        (20, bool(CORREO.search(texto)), "Agrega tu correo como texto, no dentro de una imagen."),
        (15, bool(TELEFONO.search(texto)), "Agrega un teléfono de 10 dígitos."),
        (15, hay["experiencia"], "Pon una sección titulada «Experiencia»."),
        (15, hay["educación"], "Pon una sección titulada «Educación»."),
        (10, hay["habilidades"], "Pon una sección titulada «Habilidades»."),
    ])
    vacias = [f for f in FRASES_VACIAS if f in plano]
    evaluar("Claridad", [
        (40, hay["perfil"], "Abre con un perfil de 2 o 3 líneas: qué haces, en qué eres fuerte y qué buscas."),
        (30, len(re.findall(r"\b(?:19|20)\d{2}\b", texto)) >= 2, "Pon fechas de inicio y fin en cada empleo y estudio."),
        (30, 1 - len(vacias) / 3, "Cambia frases como «responsable de» o «proactivo» por lo que hiciste y qué resultado dio."),
    ])
    evaluar("Impacto", [
        (50, len(set(m.group() for m in VERBOS.finditer(plano))) / 5, "Empieza cada punto de tu experiencia con un verbo: coordiné, instalé, reduje, vendí."),
        (50, len(LOGROS.findall(plano)) / 3, "Agrega al menos tres datos reales: porcentajes, dinero, personas o tiempo."),
    ])
    if coberturas:
        evaluar("Enfoque", [(100, max(coberturas) / 70, "Usa las palabras de la vacante que sí describen tu experiencia.")])
    else:
        evaluar("Enfoque", [
            (40, hay["perfil"], None),
            (30, hay["habilidades"], None),
            (30, "linkedin" in plano or "github" in plano or "portafolio" in plano, "Incluye tu LinkedIn o portafolio."),
        ])
    vinetas = sum(linea[0] in "•●○▪■◦‣➢✓-–*·\uf0b7\uf0a7" for linea in lineas)
    evaluar("Legibilidad", [
        (40, palabras / 200 if palabras < 200 else 1 if palabras <= 900 else 900 / palabras,
         "Desarrolla más tu experiencia: hay muy poco texto." if palabras < 200 else "Recorta: una o dos páginas bastan."),
        (30, vinetas / 4, "Usa viñetas cortas en tu experiencia en lugar de párrafos."),
        (30, not any(len(linea.split()) > 45 for linea in lineas), "Parte los párrafos largos en puntos de una o dos líneas."),
    ])
    if palabras < 20:
        areas = dict.fromkeys(areas, 0)
        acciones = acciones[:1]
    pesos = {"ATS": 0.25, "Claridad": 0.2, "Impacto": 0.25, "Enfoque": 0.15, "Legibilidad": 0.15}
    acciones.sort(key=lambda a: -a[0] * pesos[a[1]])
    return {
        "puntaje": round(sum(areas[a] * p for a, p in pesos.items())),
        "areas": areas,
        "acciones": [{"area": area, "texto": accion} for _, area, accion in acciones[:6]],
    }


def ocultar_contacto(texto):
    """Cambia correos, enlaces, teléfonos y el nombre del encabezado por etiquetas antes de mandar el texto a la IA."""
    datos = {}

    def etiqueta(tipo):
        def cambiar(m):
            clave = f"[{tipo}{len(datos) + 1}]"
            datos[clave] = m.group()
            return clave
        return cambiar

    texto = CORREO.sub(etiqueta("CORREO"), texto)
    texto = ENLACE.sub(etiqueta("ENLACE"), texto)
    texto = TELEFONO.sub(etiqueta("TELEFONO"), texto)
    nombre = buscar_nombre(texto)
    if nombre:
        patron = r"(?<!\w)" + r"\s+".join(map(re.escape, nombre.split())) + r"(?!\w)"
        texto = re.sub(patron, etiqueta("NOMBRE"), texto, flags=re.I)
    return texto, datos


def buscar_nombre(texto):
    """El nombre suele ir en las primeras líneas, junto a los datos de contacto. Si hay duda, no devuelve nada."""
    lineas = [linea.strip() for linea in texto[:1500].splitlines() if linea.strip()]
    if not re.search(r"\[(?:CORREO|ENLACE|TELEFONO)\d+\]", "\n".join(lineas[:12])):
        return ""
    for linea in lineas[:4]:
        candidato = re.sub(r"^nombre(?: completo)?\s*:\s*", "", re.split(r"[|•·,\[]| [-–—] ", linea)[0], flags=re.I).strip()
        palabras = candidato.split()
        mayusculas = [p for p in palabras if p.lower() not in ("de", "del", "la", "las", "los", "y")]
        if (len(mayusculas) >= 2 and len(palabras) <= 7 and not NO_ES_NOMBRE.search(normalizar(candidato))
                and all(p[0].isupper() and re.sub(r"[.'’-]", "", p).isalpha() for p in mayusculas)):
            return candidato
    return ""


def restaurar_contacto(texto, datos):
    for clave, valor in datos.items():
        texto = texto.replace(clave, valor)
    return texto
