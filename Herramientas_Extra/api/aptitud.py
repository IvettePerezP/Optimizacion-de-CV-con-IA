"""Separa una vacante en requisitos y busca cada uno en el CV con reglas fijas.

El navegador calcula el porcentaje, porque la persona puede responder que sí
cumple algo que su CV no dice. Los estados son «si», «parcial» y «no».
"""
import re

from diagnostico import normalizar, raiz, tokenizar

MAX_REQUISITOS = 12
GENERICAS = set(
    "experiencia conocimiento conocimientos conocer dominio manejo nivel anos meses minima minimos area areas "
    "similar similares afin afines carrera capacidad habilidad habilidades comprobable comprobables demostrable "
    "solido solida solidos basico basica basicos intermedio avanzado excelente buen buena gusto preferente "
    "preferentemente plus valoramos necesario necesaria obligatorio escolaridad general generales uso usar "
    "experience knowledge skills years strong required preferred ability minimum least plus".split()
)
TITULO_REQUISITOS = re.compile(r"^\W*(requisitos|requerimientos|perfil|que buscamos|lo que buscamos|"
                               r"deseables?|requirements|qualifications)\b(?:[^:]{0,40}:|.{0,12})$")
TITULO_OTRO = re.compile(r"^\W*(ofrecemos|te ofrecemos|beneficios|prestaciones|que ofrecemos|lo que ofrecemos|sueldo|salario|horario|"
                         r"funciones|actividades|responsabilidades|sobre nosotros|acerca de|postulate|interesad\w+|benefits|"
                         r"we offer|responsibilities|about)\b.{0,40}$")
PISTAS = re.compile(r"experiencia|conocimiento|dominio|manejo de|licenciatur|ingenier|titulad|pasante|tecnic[oa] en|bachillerato|"
                    r"preparatoria|carrera|ingles|certific|\banos\b|licencia de|disponibilidad|habilidad|experience|knowledge|"
                    r"degree|proficien|english")
OPCIONAL = re.compile(r"deseable|preferente|\bplus\b|valora|opcional|nice to have|preferred|bonus")
ANOS = re.compile(r"(\d{1,2})\s*(?:\+|o mas)?\s*(?:anos|years)")
NIVELES = [("a1", 1), ("a2", 2), ("basico", 2), ("basic", 2), ("b1", 3), ("intermedio", 3), ("intermediate", 3), ("b2", 4),
           ("conversacional", 4), ("avanzado", 5), ("advanced", 5), ("c1", 5), ("fluido", 5), ("fluent", 5), ("c2", 6),
           ("nativo", 6), ("bilingue", 6)]


def separar_requisitos(descripcion):
    """Devuelve [{texto, indispensable}] a partir del texto de la vacante."""
    dentro, opcional, bajo_titulo, con_pista, resto = None, False, [], [], []
    for linea in re.split(r"[\n•●▪◦;]|\.\s+(?=[A-ZÁÉÍÓÚ¿¡])", descripcion):
        linea = linea.strip(" \t\r-–*·.✓➢")
        plano = normalizar(linea)
        if not linea:
            continue
        if TITULO_OTRO.match(plano) and len(plano.split()) <= 5:
            dentro = False
            continue
        if len(plano.split()) <= 5 and TITULO_REQUISITOS.match(plano):
            dentro, opcional = True, bool(OPCIONAL.search(plano))
            continue
        linea = re.sub(r"^(?:requisitos|requerimientos|requirements)\s*:\s*", "", linea, flags=re.I)
        if not 1 <= len(linea.split()) <= 45:
            continue
        requisito = {"texto": linea[:220], "indispensable": not (opcional or OPCIONAL.search(plano))}
        if dentro:
            bajo_titulo.append(requisito)
        elif dentro is None:
            (con_pista if PISTAS.search(plano) else resto).append(requisito)
    return (bajo_titulo or con_pista or resto)[:MAX_REQUISITOS]


def nivel_ingles(plano):
    """Nivel de inglés que aparece junto a la palabra; 0 si no hay inglés y None si no dice nivel."""
    m = re.search(r"\b(?:ingles|english)\b", plano)
    if not m:
        return 0
    cerca = re.split(r"[\n;]", plano[m.start():m.start() + 45])[0]
    antes = re.split(r"[\n;,]", plano[max(0, m.start() - 20):m.start()])[-1]
    niveles = [n for clave, n in NIVELES if re.search(rf"\b{clave}\b", cerca + " " + antes)]
    return max(niveles) if niveles else None


def buscar_en_cv(requisito, plano_cv, raices_cv):
    plano = normalizar(requisito)
    if re.search(r"\b(?:ingles|english)\b", plano) and len(plano.split()) <= 8:
        tiene, pide = nivel_ingles(plano_cv), nivel_ingles(plano)
        if tiene == 0:
            return "no"
        return "si" if pide is None or (tiene or 0) >= pide else "parcial"
    palabras = {n for n, _ in tokenizar(requisito)} - GENERICAS
    presentes = sum(raiz(p) in raices_cv for p in palabras) / len(palabras) if palabras else 0
    estado = "si" if presentes >= 0.6 else "parcial" if presentes >= 0.3 else "no"
    anos = ANOS.search(plano)
    if anos and estado == "si" and not any(int(a) >= int(anos[1]) for a in ANOS.findall(plano_cv)):
        return "parcial"  # el tema aparece, pero el CV no dice cuántos años
    return estado


def revisar_requisitos(texto_cv, descripcion):
    plano_cv = normalizar(texto_cv)
    raices = {raiz(n) for n, _ in tokenizar(texto_cv)}
    return [{**r, "estado": buscar_en_cv(r["texto"], plano_cv, raices), "evidencia": ""}
            for r in separar_requisitos(descripcion)]


def validar_requisitos_ia(lista, texto_cv):
    """Acepta lo que dice la IA solo si la cita que da como prueba está en el CV."""
    plano_cv = " ".join(normalizar(texto_cv).split())
    limpios = []
    for r in lista if isinstance(lista, list) else []:
        if not isinstance(r, dict) or not str(r.get("texto") or "").strip():
            continue
        estado = r.get("estado") if r.get("estado") in ("si", "parcial", "no") else "no"
        evidencia = str(r.get("evidencia") or "").strip(" .«»\"'")[:200]
        if estado == "no" or len(evidencia) < 2 or " ".join(normalizar(evidencia).split()) not in plano_cv:
            estado, evidencia = "no", ""
        limpios.append({"texto": str(r["texto"]).strip()[:220], "indispensable": r.get("indispensable") is not False,
                        "estado": estado, "evidencia": evidencia})
    return limpios[:MAX_REQUISITOS]
