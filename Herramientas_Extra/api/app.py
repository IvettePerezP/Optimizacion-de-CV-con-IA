import ipaddress
import json
import math
import os
import re
import socket
from collections import Counter
from io import BytesIO
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, send_file
from flask_cors import CORS
from google import genai
from google.genai import types
from pypdf import PdfReader
from pypdf.errors import PyPdfError


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
cliente_ia = (
    genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=40_000))
    if api_key
    else None
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"))
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # CV en PDF de hasta 5 MB
CORS(app)

MAX_BYTES_URL = 2 * 1024 * 1024
MAX_REDIRECCIONES = 4
IA_NO_DISPONIBLE = "Sugerencia de IA no disponible por el momento. Intenta de nuevo en unos minutos."
CONSEJOS_BASE = [
    "Sustituye frases pasivas por verbos de acción: 'Lideré', 'Desarrollé', 'Implementé' u 'Optimicé'.",
    "Cuantifica tus logros con porcentajes, tiempos o volumen, siempre con datos reales.",
    "Menciona en tu experiencia las herramientas que pide la vacante y que sí dominas.",
    "Usa la fórmula STAR (Situación, Tarea, Acción, Resultado) en cada viñeta.",
]

STOPWORDS_ES = {
    "de", "la", "que", "el", "en", "los", "del", "las", "por", "para",
    "con", "una", "como", "mas", "sus", "este", "porque", "esta", "desde",
    "sobre", "entre", "tambien", "pero", "sin", "ser", "son", "han", "hay",
}


def es_url_publica(url):
    """Solo acepta http(s) hacia direcciones públicas, nunca hacia la red interna del servidor."""
    partes = urlparse(url)
    if partes.scheme not in ("http", "https") or not partes.hostname:
        return False
    try:
        puerto = partes.port or (443 if partes.scheme == "https" else 80)
        direcciones = socket.getaddrinfo(partes.hostname, puerto, type=socket.SOCK_STREAM)
        return bool(direcciones) and all(
            ipaddress.ip_address(d[4][0].split("%")[0]).is_global for d in direcciones
        )
    except (OSError, ValueError):
        return False


def descargar_html(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    for _ in range(MAX_REDIRECCIONES):
        if not es_url_publica(url):
            return None
        with requests.get(url, headers=headers, timeout=10, stream=True, allow_redirects=False) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["Location"])
                continue
            r.raise_for_status()
            contenido = b""
            for bloque in r.iter_content(65536):
                contenido += bloque
                if len(contenido) >= MAX_BYTES_URL:
                    break
            return contenido
    return None


def extraer_texto_url(url):
    try:
        html = descargar_html(url.strip())
        if not html:
            return None
        soup = BeautifulSoup(html, "html.parser")

        for script in soup(["script", "style"]):
            script.extract()

        texto = soup.get_text(separator=" ")
        lineas = (linea.strip() for linea in texto.splitlines())
        trozos = (frase.strip() for linea in lineas for frase in linea.split("  "))
        return "\n".join(chunk for chunk in trozos if chunk)
    except Exception:
        app.logger.warning("No se pudo leer la URL de la vacante", exc_info=True)
        return None


def extraer_texto_pdf(archivo):
    pdf = PdfReader(archivo)
    return "".join([page.extract_text() or "" for page in pdf.pages])[:6000]


def resolver_texto_vacante(desc, url):
    if url and url.strip().startswith("http"):
        texto_url = extraer_texto_url(url)
        if texto_url:
            return texto_url
    return desc or ""


def preguntar_gemini(prompt):
    respuesta = cliente_ia.models.generate_content(model=GEMINI_MODEL, contents=prompt)
    texto = (respuesta.text or "").strip()
    if not texto:
        raise ValueError("Gemini devolvió una respuesta vacía")
    return texto


def leer_json_ia(texto):
    return json.loads(texto.replace("```json", "").replace("```", "").strip())


def generar_con_gemini(prompt, fallback):
    if not cliente_ia:
        return fallback

    try:
        return preguntar_gemini(prompt)
    except Exception:
        app.logger.exception("Error al generar el documento con Gemini")
        return f"{fallback}\n\nNota: la IA no respondió; este es un borrador básico."


def enviar_txt(nombre_archivo, contenido):
    buffer = BytesIO(contenido.encode("utf-8"))
    return send_file(
        buffer,
        as_attachment=True,
        download_name=nombre_archivo,
        mimetype="text/plain; charset=utf-8",
    )


def obtener_sugerencia_puestos(texto_cv):
    if not cliente_ia:
        return "Sugerencia de IA no disponible: falta configurar GEMINI_API_KEY o GOOGLE_API_KEY."

    try:
        prompt = f"""
        Actua como un Headhunter de alto nivel especializado en Ingenieria y Tecnologia.
        Analiza profundamente el siguiente CV y determina, mediante inferencia logica,
        los dos perfiles profesionales donde el candidato tendria mayor exito inmediato.

        Formato de respuesta estrictamente breve:
        1. PUESTO IDEAL EN INDUSTRIA: El rol tecnico/industrial que mejor explote su experiencia.
        2. PUESTO IDEAL EN TI: El rol tecnologico que mejor se adapte a su perfil.
        3. ANALISIS DE POTENCIAL: Justifica la eleccion basada en sus habilidades mas fuertes.

        Texto del CV: {texto_cv[:3000]}
        """
        return preguntar_gemini(prompt)
    except Exception:
        app.logger.exception("Error al pedir la sugerencia de puestos")
        return IA_NO_DISPONIBLE


def obtener_consejos_redaccion(texto_cv, resultados_vs):
    if not cliente_ia:
        return CONSEJOS_BASE

    faltantes = sorted({kw for r in resultados_vs for kw in r["faltantes"]})
    titulo = resultados_vs[0]["titulo"] if resultados_vs else "Puesto objetivo"
    prompt = f"""
    Actua como reclutador experto en optimizacion de CV para ATS.
    Compara la experiencia de este CV con la vacante "{titulo}".
    Palabras clave faltantes: {", ".join(faltantes) or "ninguna principal"}.
    Da exactamente 4 consejos concretos para reescribir la experiencia, sin inventar datos.
    Responde unicamente con un arreglo JSON de 4 textos en espanol, sin markdown.

    CV:
    {texto_cv[:3500]}
    """
    try:
        consejos = leer_json_ia(preguntar_gemini(prompt))
        if isinstance(consejos, list) and consejos:
            return [str(c) for c in consejos[:4]]
    except Exception:
        app.logger.exception("Error al generar los consejos de redacción")
    return CONSEJOS_BASE


def auditar_ats(texto_completo):
    reporte = {"legibilidad": False, "contacto": False, "secciones": [], "errores": []}

    if len(texto_completo.strip()) > 100:
        reporte["legibilidad"] = True
    else:
        reporte["errores"].append("ALERTA: El PDF no tiene texto legible.")
        return reporte

    if re.search(r"[\w\.-]+@[\w\.-]+", texto_completo) or re.search(
        r"\d{3}[-.\s]?\d{3}[-.\s]?\d{4}", texto_completo
    ):
        reporte["contacto"] = True

    for sec in ["experiencia", "educacion", "educación", "habilidades", "perfil"]:
        if sec in texto_completo.lower():
            reporte["secciones"].append(sec.capitalize())

    return reporte


def tokenizar(texto):
    return [
        token
        for token in re.findall(r"[a-zA-ZáéíóúñÁÉÍÓÚÑ]{4,}", texto.lower())
        if token not in STOPWORDS_ES
    ]


def similitud_coseno(tokens_a, tokens_b):
    conteo_a = Counter(tokens_a)
    conteo_b = Counter(tokens_b)
    if not conteo_a or not conteo_b:
        return 0

    comunes = set(conteo_a) & set(conteo_b)
    producto = sum(conteo_a[token] * conteo_b[token] for token in comunes)
    norma_a = math.sqrt(sum(valor * valor for valor in conteo_a.values()))
    norma_b = math.sqrt(sum(valor * valor for valor in conteo_b.values()))
    return producto / (norma_a * norma_b) if norma_a and norma_b else 0


def calcular_vs(texto_cv, texto_vacante):
    if not texto_vacante or not texto_cv:
        return 0, 0, []

    try:
        tokens_cv = tokenizar(texto_cv)
        tokens_vacante = tokenizar(texto_vacante)
        score_pct = round(similitud_coseno(tokens_cv, tokens_vacante) * 100, 1)
        calificacion_10 = round(score_pct / 10, 1)

        vocab_cv = set(tokens_cv)
        keywords = [token for token, _ in Counter(tokens_vacante).most_common(40)]
        faltantes = [kw for kw in keywords if kw not in vocab_cv]

        return calificacion_10, score_pct, faltantes[:8]
    except Exception:
        return 0, 0, []


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/extraer_vacante", methods=["POST"])
def api_extraer_vacante():
    data = request.get_json(silent=True)
    url = data.get("url") if isinstance(data, dict) else None

    if not isinstance(url, str) or not url.strip().startswith("http"):
        return jsonify({"error": "URL no valida"}), 400

    texto_sucio = extraer_texto_url(url)
    if not texto_sucio:
        return jsonify({"error": "No se pudo leer el contenido de la URL"}), 400

    if not cliente_ia:
        return jsonify({"titulo": "Puesto Detectado", "descripcion": texto_sucio[:500]})

    try:
        prompt = (
            "Extrae el titulo del puesto, la empresa y un resumen de los requisitos "
            "clave. Responde unicamente en formato JSON puro sin bloques de codigo "
            f"ni markdown con las llaves 'titulo', 'empresa' y 'descripcion'. Texto: {texto_sucio[:2500]}"
        )
        info = leer_json_ia(preguntar_gemini(prompt))
        return jsonify(
            {
                "titulo": info.get("titulo") or "Puesto Detectado",
                "empresa": info.get("empresa") or "",
                "descripcion": info.get("descripcion") or texto_sucio[:500],
            }
        )
    except Exception:
        app.logger.exception("Error al resumir la vacante")
        return jsonify({"titulo": "Puesto Detectado", "descripcion": texto_sucio[:500]})


@app.route("/analizar", methods=["POST"])
def analizar_compatibilidad():
    if "cv-upload" not in request.files:
        return jsonify({"error": "No se recibio archivo PDF"}), 400

    archivo = request.files["cv-upload"]

    try:
        texto_completo = extraer_texto_pdf(archivo)
        texto_cv = texto_completo[:4000]

        auditoria = auditar_ats(texto_cv)
        sugerencia_ia = obtener_sugerencia_puestos(texto_cv)

        resultados_vs = []
        for i in range(1, 11):
            titulo = request.form.get(f"vacante_titulo_{i}")
            desc = request.form.get(f"vacante_desc_{i}")
            url = request.form.get(f"vacante_url_{i}")

            texto_vacante = resolver_texto_vacante(desc, url)

            if texto_vacante:
                titulo = titulo or f"Vacante {i}"
                nota_10, nota_pct, faltantes = calcular_vs(texto_cv, texto_vacante)
                resultados_vs.append(
                    {
                        "titulo": titulo,
                        "calificacion_10": nota_10,
                        "veredicto": "Perfil altamente calificado" if nota_10 >= 7 else "Requiere ajustes ATS",
                        "compatibilidad": nota_pct,
                        "faltantes": faltantes,
                        "texto_vacante": texto_vacante[:3500],
                    }
                )

        return jsonify(
            {
                "status": "success",
                "texto_cv": texto_completo,
                "auditoria": auditoria,
                "analisis_vs": resultados_vs,
                "sugerencia_ia": sugerencia_ia,
                "consejos_redaccion": obtener_consejos_redaccion(texto_cv, resultados_vs),
            }
        )
    except PyPdfError:
        return jsonify({"error": "No se pudo leer el PDF. Revisa que no esté dañado o protegido."}), 400
    except Exception:
        app.logger.exception("Error al procesar la solicitud")
        return jsonify({"error": "Ocurrió un error al procesar tu solicitud."}), 500


def redactar_cover_letter(titulo, texto_cv, texto_vacante):
    prompt = f"""
    Redacta una carta de presentacion profesional en espanol para postular a: {titulo}.
    Usa un tono claro, humano y directo. Debe tener 4 parrafos cortos.
    Conecta la experiencia del CV con los requisitos de la vacante sin inventar datos.
    Cierra con disponibilidad para entrevista.

    CV:
    {texto_cv[:4500]}

    Vacante:
    {texto_vacante[:3500]}
    """
    fallback = (
        f"Carta de presentacion para {titulo}\n\n"
        "Estimado equipo de seleccion:\n\n"
        "Comparto mi postulacion para la vacante indicada. Mi perfil tecnico presenta "
        "experiencia y habilidades relacionadas con los requisitos descritos, y me interesa "
        "aportar valor desde una perspectiva orientada a resultados.\n\n"
        "Quedo a disposicion para ampliar cualquier informacion en entrevista.\n"
    )
    return generar_con_gemini(prompt, fallback)


def redactar_cv_corregido(titulo, texto_cv, texto_vacante):
    auditoria = auditar_ats(texto_cv)
    _, nota_pct, faltantes = calcular_vs(texto_cv, texto_vacante)
    prompt = f"""
    Reescribe y corrige este CV en espanol para mejorar su compatibilidad ATS con la vacante.
    No inventes empresas, fechas, grados ni certificaciones. Conserva solo informacion del CV original.
    Si faltan datos importantes, agrega una seccion final llamada "Recomendaciones para completar".
    Usa formato limpio con estas secciones: Perfil profesional, Experiencia, Educacion,
    Habilidades tecnicas, Palabras clave alineadas a la vacante y Recomendaciones.

    Vacante objetivo: {titulo}
    Compatibilidad actual: {nota_pct}%
    Palabras clave faltantes detectadas: {", ".join(faltantes) if faltantes else "ninguna principal"}
    Auditoria ATS: {json.dumps(auditoria, ensure_ascii=False)}

    CV original:
    {texto_cv[:5000]}

    Vacante:
    {texto_vacante[:3500]}
    """
    fallback = (
        f"CV corregido para: {titulo}\n\n"
        f"Compatibilidad actual estimada: {nota_pct}%\n"
        f"Palabras clave a reforzar: {', '.join(faltantes) if faltantes else 'sin faltantes principales'}\n\n"
        "Perfil profesional\n"
        f"{texto_cv[:1200]}\n\n"
        "Recomendaciones para completar\n"
        "- Refuerza el CV con logros medibles.\n"
        "- Incluye herramientas, tecnologias y competencias mencionadas en la vacante.\n"
        "- Usa secciones claras para experiencia, educacion y habilidades.\n"
    )
    return generar_con_gemini(prompt, fallback)


@app.route("/generar_cover_letter", methods=["POST"])
def generar_cover_letter():
    if "cv-upload" not in request.files:
        return jsonify({"error": "No se recibio archivo PDF"}), 400

    archivo = request.files["cv-upload"]
    titulo = request.form.get("vacante_titulo") or "la vacante"
    desc = request.form.get("vacante_desc")
    url = request.form.get("vacante_url")

    try:
        texto_cv = extraer_texto_pdf(archivo)
        texto_vacante = resolver_texto_vacante(desc, url)
        if not texto_vacante:
            return jsonify({"error": "Agrega una URL o descripcion de la vacante."}), 400

        contenido = redactar_cover_letter(titulo, texto_cv, texto_vacante)
        return enviar_txt("cover_letter.txt", contenido)
    except PyPdfError:
        return jsonify({"error": "No se pudo leer el PDF. Revisa que no esté dañado o protegido."}), 400
    except Exception:
        app.logger.exception("Error al procesar la solicitud")
        return jsonify({"error": "Ocurrió un error al procesar tu solicitud."}), 500


@app.route("/corregir_cv", methods=["POST"])
def corregir_cv():
    if "cv-upload" not in request.files:
        return jsonify({"error": "No se recibio archivo PDF"}), 400

    archivo = request.files["cv-upload"]
    titulo = request.form.get("vacante_titulo") or "Vacante objetivo"
    desc = request.form.get("vacante_desc")
    url = request.form.get("vacante_url")

    try:
        texto_cv = extraer_texto_pdf(archivo)
        texto_vacante = resolver_texto_vacante(desc, url)
        if not texto_vacante:
            return jsonify({"error": "Agrega una URL o descripcion de la vacante."}), 400

        contenido = redactar_cv_corregido(titulo, texto_cv, texto_vacante)
        return enviar_txt("cv_corregido_ats.txt", contenido)
    except PyPdfError:
        return jsonify({"error": "No se pudo leer el PDF. Revisa que no esté dañado o protegido."}), 400
    except Exception:
        app.logger.exception("Error al procesar la solicitud")
        return jsonify({"error": "Ocurrió un error al procesar tu solicitud."}), 500


@app.route("/generar_documento", methods=["POST"])
def generar_documento():
    """Genera la carta o el CV corregido con el texto que ya se analizó en la página."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Solicitud no válida."}), 400

    texto_cv = str(data.get("cv_texto") or "")[:6000]
    texto_vacante = str(data.get("vacante_desc") or "")[:3500]
    titulo = str(data.get("vacante_titulo") or "Vacante objetivo")[:200]
    if not texto_cv.strip() or not texto_vacante.strip():
        return jsonify({"error": "Primero analiza tu CV con una vacante."}), 400

    redactar = redactar_cover_letter if data.get("tipo") == "cover" else redactar_cv_corregido
    return jsonify({"contenido": redactar(titulo, texto_cv, texto_vacante)})


@app.errorhandler(413)
def archivo_muy_grande(_error):
    return jsonify({"error": "El archivo es muy grande. El máximo es 5 MB."}), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
