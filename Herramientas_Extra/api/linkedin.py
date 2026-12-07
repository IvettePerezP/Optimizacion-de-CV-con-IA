"""Revisión del perfil de LinkedIn a partir del PDF que exporta LinkedIn o de texto pegado.

No se visita linkedin.com: la persona trae su propia información.
"""
import re

from diagnostico import LOGROS, VERBOS, comparar, normalizar, raiz, tokenizar

TITULOS = {
    "contactar": "contacto", "contacto": "contacto", "contact": "contacto",
    "aptitudes principales": "aptitudes", "principales aptitudes": "aptitudes", "top skills": "aptitudes",
    "extracto": "acerca", "acerca de": "acerca", "summary": "acerca",
    "experiencia": "experiencia", "experience": "experiencia",
    "educacion": "educacion", "education": "educacion",
    "languages": "otro", "idiomas": "otro", "certifications": "otro", "certificaciones": "otro",
    "honors-awards": "otro", "publications": "otro", "patents": "otro",
}
EXTRAS = {
    "foto": (30, "Pon una foto donde se vea bien tu cara."),
    "portada": (15, "Cambia la portada gris por una relacionada con tu área."),
    "ubicacion": (20, "Agrega tu ciudad: quienes reclutan filtran por ubicación."),
    "url": (15, "Personaliza la dirección de tu perfil y quita los números del final."),
    "recomendaciones": (20, "Pide una recomendación a alguien que haya trabajado o estudiado contigo."),
}
PESOS = {"Titular": 0.25, "Acerca de": 0.25, "Experiencia": 0.25, "Aptitudes": 0.15, "Presentación": 0.1}


def leer_perfil(lector):
    """Separa el PDF de LinkedIn en secciones. El nombre es el texto más grande de la primera página."""
    trozos, paginas = [], []

    def visitar(texto, cm, tm, _fuente, tamano):
        if texto.strip():
            trozos.append((round(abs(tamano * (tm[3] or tm[1]) * (cm[3] or 1)), 1), " ".join(texto.split())))

    for i in range(min(len(lector.pages), 8)):
        paginas.append(lector.pages[i].extract_text(visitor_text=visitar if i == 0 else None) or "")
    texto = "\n".join(paginas)
    secciones, actual = {}, "inicio"
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea or re.fullmatch(r"(?:page|pagina) \d+ (?:of|de) \d+", normalizar(linea)):
            continue
        clave = TITULOS.get(normalizar(linea))
        if clave:
            actual = clave
            continue
        secciones.setdefault(actual, []).append(linea)
    if "linkedin.com/in/" not in re.sub(r"\s", "", texto) or not {"experiencia", "educacion", "acerca"} & secciones.keys():
        return None

    nombre = max(trozos, key=lambda t: t[0])[1] if trozos else ""
    encabezado = []
    for lineas in secciones.values():
        for i, linea in enumerate(lineas):
            if nombre and linea == nombre:
                encabezado = lineas[i + 1:]
                del lineas[i:]
                break
        if encabezado:
            break
    return {
        "titular": " ".join(encabezado[:-1] if len(encabezado) > 1 else encabezado)[:220],
        "acerca": "\n".join(secciones.get("acerca", []))[:2600],
        "experiencia": "\n".join(secciones.get("experiencia", []))[:6000],
        "aptitudes": ", ".join(secciones.get("aptitudes", []))[:1500],
    }


def revisar_perfil(p, extras, puesto="", vacante=""):
    titular, acerca, experiencia = (normalizar(p[c]) for c in ("titular", "acerca", "experiencia"))
    aptitudes = [a for a in re.split(r"[,\n;•|]", p["aptitudes"]) if a.strip()]
    meta = {raiz(n) for n, _ in tokenizar(puesto)}

    def menciona(texto):
        return sum(r in {raiz(n) for n, _ in tokenizar(texto)} for r in meta) / len(meta) if meta else 1

    def verbos(texto):
        return len({m.group() for m in VERBOS.finditer(texto)})

    vacio = re.search(r"en busca de|busco empleo|buscando (?:empleo|trabajo|oportunidad)|desemplead|open to work|looking for", titular)
    reglas = {
        "Titular": [
            (40, len(titular) / 50, "Aprovecha los 220 caracteres del titular: puesto, especialidad y herramientas."),
            (20, bool(titular) and not vacio, "Cambia «en busca de empleo» por lo que sabes hacer. Para avisar que buscas, usa «Open to work»."),
            (40, bool(titular) and menciona(p["titular"]), f"Pon en tu titular el puesto que buscas: {puesto}." if puesto else None),
        ],
        "Acerca de": [
            (50, len(acerca.split()) / 80, "Escribe un «Acerca de» de 80 palabras o más: qué haces, qué has logrado y qué buscas."),
            (30, (verbos(acerca) >= 2) / 2 + bool(LOGROS.search(acerca)) / 2, "Incluye en tu «Acerca de» un logro con un dato real."),
            (20, bool(re.search(r"@|contact|escrib|mensaje|busco|me interesa|reach|looking", acerca)),
             "Cierra tu «Acerca de» con lo que buscas y cómo contactarte."),
        ],
        "Experiencia": [
            (40, len(experiencia.split()) / 60, "Describe qué hiciste en cada puesto, no solo el nombre y las fechas."),
            (30, verbos(experiencia) / 4, "Empieza cada punto de tu experiencia con un verbo: coordiné, instalé, reduje."),
            (30, len(LOGROS.findall(experiencia)) / 2, "Agrega a tu experiencia al menos dos datos reales: porcentajes, dinero, personas o tiempo."),
        ],
        "Aptitudes": [
            (60, len(aptitudes) / 10, "Agrega al menos 10 aptitudes que de verdad tengas. LinkedIn permite hasta 100."),
            (40, bool(aptitudes) and menciona(p["aptitudes"] + " " + p["titular"]), "Incluye aptitudes del puesto que buscas."),
        ],
        "Presentación": [(puntos, clave in extras, accion) for clave, (puntos, accion) in EXTRAS.items()],
    }
    areas, acciones = {}, []
    for area, lista in reglas.items():
        total = 0
        for puntos, proporcion, accion in lista:
            proporcion = min(1, max(0, float(proporcion)))
            total += puntos * proporcion
            if proporcion < 1 and accion:
                acciones.append((puntos * (1 - proporcion) * PESOS[area], area, accion))
        areas[area] = round(total)
    acciones.sort(key=lambda a: -a[0])
    return {
        "puntaje": round(sum(areas[a] * peso for a, peso in PESOS.items())),
        "areas": areas,
        "acciones": [{"area": area, "texto": accion} for _, area, accion in acciones[:7]],
        "comparacion": comparar("\n".join(p.values()), vacante) if vacante.strip() else None,
    }
