"""Servidor MCP sin sesiones: permite que asistentes como Claude o ChatGPT usen las herramientas de MimaTuCV.

Habla las versiones con «initialize». Los clientes más nuevos reciben 400 sin cuerpo y, según la
especificación, vuelven a intentar con «initialize». Usa solo las reglas fijas: no llama a Gemini.
"""
import json

from aptitud import revisar_requisitos
from diagnostico import comparar, diagnosticar, normalizar
from linkedin import revisar_perfil

VERSIONES = ("2025-11-25", "2025-06-18", "2025-03-26")
ORIGENES = ("https://claude.ai", "https://claude.com", "https://chatgpt.com", "https://chat.openai.com")
MAXIMO = 12_000


def _texto(descripcion):
    return {"type": "string", "description": descripcion, "maxLength": MAXIMO}


def _herramienta(nombre, titulo, descripcion, campos, obligatorios):
    return {"name": nombre, "title": titulo, "description": descripcion,
            "inputSchema": {"type": "object", "properties": campos, "required": obligatorios},
            "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}}


HERRAMIENTAS = [
    _herramienta("revisar_cv", "Revisar CV", "Da un puntaje de 0 a 100 a un CV en español y las mejoras que más lo suben. "
                 "Para cuidar la privacidad, se puede cambiar el nombre, correo y teléfono por datos de ejemplo.",
                 {"cv": _texto("Texto completo del CV, con saltos de línea")}, ["cv"]),
    _herramienta("comparar_con_vacante", "¿Soy apto?", "Separa los requisitos de una vacante y dice cuáles demuestra el CV. "
                 "Que algo no aparezca no significa que la persona no lo tenga: conviene preguntarle.",
                 {"cv": _texto("Texto del CV"), "vacante": _texto("Descripción de la vacante con sus requisitos")}, ["cv", "vacante"]),
    _herramienta("revisar_linkedin", "Revisar LinkedIn", "Da un puntaje a un perfil de LinkedIn a partir de su texto y dice qué mejorar.",
                 {"titular": _texto("Titular"), "acerca": _texto("Sección «Acerca de»"), "experiencia": _texto("Experiencia"),
                  "aptitudes": _texto("Aptitudes separadas por comas"), "puesto": _texto("Puesto que busca")}, ["titular"]),
    _herramienta("buscar_consejos", "Buscar consejos", "Busca en las guías de MimaTuCV consejos sobre CV, entrevistas, cartas, vacantes, fraudes y LinkedIn.",
                 {"tema": _texto("Palabras que buscar, por ejemplo «sueldo» o «sin experiencia»")}, ["tema"]),
]


def buscar_consejos(tema, guias):
    palabras = [p.rstrip("s") for p in normalizar(tema).split() if len(p) > 3][:8]
    hallados = []
    for slug, guia in guias.items():
        for seccion, puntos in guia["secciones"]:
            for punto in puntos:
                texto = punto if isinstance(punto, str) else " ".join(punto)
                aciertos = sum(p in normalizar(f"{texto} {seccion}") for p in palabras)
                if aciertos:
                    hallados.append((aciertos, texto, slug))
    hallados.sort(key=lambda h: -h[0])
    return hallados[:8]


def llamar(nombre, a, guias, sitio):
    if nombre == "revisar_cv":
        return {**diagnosticar(a["cv"]), "fuente": sitio}
    if nombre == "comparar_con_vacante":
        return {"palabras_clave": comparar(a["cv"], a["vacante"]), "requisitos": [
            {k: r[k] for k in ("texto", "indispensable", "estado")} for r in revisar_requisitos(a["cv"], a["vacante"])
        ], "fuente": f"{sitio}/soy-apto"}
    if nombre == "revisar_linkedin":
        perfil = {c: a.get(c, "") for c in ("titular", "acerca", "experiencia", "aptitudes")}
        # Foto, portada y demás no vienen en el texto, así que no se cuentan como faltantes
        resultado = revisar_perfil(perfil, ["foto", "portada", "ubicacion", "url", "recomendaciones"], a.get("puesto", ""))
        resultado.pop("comparacion")
        resultado["areas"].pop("Presentación")
        return {**resultado, "nota": "No se evaluaron foto, portada, ciudad, dirección ni recomendaciones.", "fuente": f"{sitio}/linkedin"}
    return {"consejos": [{"texto": t, "fuente": f"{sitio}/guias/{s}"} for _, t, s in buscar_consejos(a["tema"], guias)]}


def responder(mensaje, guias, sitio):
    """Devuelve la respuesta JSON-RPC, o None si el mensaje es una notificación."""
    if not isinstance(mensaje, dict) or mensaje.get("jsonrpc") != "2.0" or not isinstance(mensaje.get("method"), str):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Solicitud inválida"}}
    if "id" not in mensaje:
        return None
    metodo = mensaje["method"]
    datos = mensaje.get("params") if isinstance(mensaje.get("params"), dict) else {}

    def salida(**contenido):
        return {"jsonrpc": "2.0", "id": mensaje["id"], **contenido}

    if metodo == "initialize":
        pedida = datos.get("protocolVersion")
        return salida(result={
            "protocolVersion": pedida if pedida in VERSIONES else VERSIONES[0], "capabilities": {"tools": {}},
            "serverInfo": {"name": "mimatucv", "title": "MimaTuCV", "version": "1.0.0", "websiteUrl": sitio},
            "instructions": "Herramientas en español para revisar un CV, compararlo con una vacante y mejorar un perfil de LinkedIn.",
        })
    if metodo == "ping":
        return salida(result={})
    if metodo == "tools/list":
        return salida(result={"tools": HERRAMIENTAS})
    if metodo != "tools/call":
        return salida(error={"code": -32601, "message": "Método no disponible"})
    herramienta = next((h for h in HERRAMIENTAS if h["name"] == datos.get("name")), None)
    if not herramienta:
        return salida(error={"code": -32602, "message": "Herramienta desconocida"})
    argumentos = datos.get("arguments") if isinstance(datos.get("arguments"), dict) else {}
    argumentos = {k: v[:MAXIMO] for k, v in argumentos.items() if isinstance(v, str)}
    faltan = [c for c in herramienta["inputSchema"]["required"] if not argumentos.get(c, "").strip()]
    if faltan:
        return salida(result={"content": [{"type": "text", "text": f"Falta: {', '.join(faltan)}"}], "isError": True})
    resultado = llamar(herramienta["name"], argumentos, guias, sitio)
    return salida(result={"content": [{"type": "text", "text": json.dumps(resultado, ensure_ascii=False)}], "isError": False})
