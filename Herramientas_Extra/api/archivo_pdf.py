"""PDF del CV para el celular, con las mismas plantillas de «Crear CV»."""
import io
import unicodedata
from xml.sax.saxutils import escape

from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate

# fuente, fuente en negritas, tamaño, tamaño del nombre, color, alineación del encabezado
PLANTILLAS = {
    "clasica": ("Times-Roman", "Times-Bold", 11, 20, "#111111", TA_CENTER),
    "moderna": ("Helvetica", "Helvetica-Bold", 10.5, 23, "#176b45", TA_LEFT),
    "harvard": ("Times-Roman", "Times-Bold", 11, 20, "#111111", TA_CENTER),
    "compacta": ("Helvetica", "Helvetica-Bold", 9.5, 16, "#111111", TA_LEFT),
}
SIN_ACENTO = {"Ł": "L", "ł": "l", "Đ": "D", "đ": "d", "ı": "i"}


def limpiar(texto):
    """Las fuentes básicas del PDF solo tienen letras latinas: quita emojis y cambia lo que se pueda."""
    salida = []
    for c in texto:
        if unicodedata.category(c) == "Cc" and c != "\n":
            c = " "
        for opcion in (c, unicodedata.normalize("NFKD", c)):
            opcion = opcion.encode("cp1252", "ignore").decode("cp1252")
            if opcion:
                break
        if not opcion and c.isalpha():
            opcion = SIN_ACENTO.get(c, "?")
        salida.append(opcion)
    return escape("".join(salida)).replace("\n", "<br/>")


def crear_pdf(lineas, plantilla):
    fuente, negrita, cuerpo, grande, color, lado = PLANTILLAS.get(str(plantilla), PLANTILLAS["clasica"])
    base = ParagraphStyle("texto", fontName=fuente, fontSize=cuerpo, leading=cuerpo * 1.32, spaceAfter=2, splitLongWords=1)
    estilos = {
        "texto": base,
        "titulo": ParagraphStyle("titulo", base, fontName=negrita, fontSize=grande, leading=grande * 1.2, textColor=color, alignment=lado),
        "puesto": ParagraphStyle("puesto", base, alignment=lado),
        "contacto": ParagraphStyle("contacto", base, alignment=lado),
        "seccion": ParagraphStyle("seccion", base, alignment=TA_CENTER if plantilla == "harvard" else TA_LEFT, fontName=negrita, fontSize=cuerpo + 1.5, leading=cuerpo * 1.4,
                                  textColor=color, spaceBefore=cuerpo * 0.9, spaceAfter=1, keepWithNext=1),
        "subtitulo": ParagraphStyle("subtitulo", base, fontName=negrita, spaceBefore=4, spaceAfter=0, keepWithNext=1),
        "fechas": ParagraphStyle("fechas", base, textColor="#444444"),
        "punto": ParagraphStyle("punto", base, leftIndent=13, bulletIndent=3),
    }
    partes, nombre = [], ""
    for linea in lineas:
        if not isinstance(linea, list) or len(linea) != 2:
            continue
        estilo, texto = str(linea[0]), limpiar(str(linea[1])[:5000].strip())
        if not texto:
            continue
        estilo = estilo if estilo in estilos else "texto"
        if estilo == "titulo" and not nombre:
            nombre = str(linea[1])[:120]
        partes.append(Paragraph(texto, estilos[estilo], bulletText="•" if estilo == "punto" else None))
        if estilo == "seccion":
            partes.append(HRFlowable(width="100%", thickness=0.8, color=color, spaceBefore=1, spaceAfter=4))
            partes[-1].keepWithNext = 1
    salida = io.BytesIO()
    SimpleDocTemplate(salida, pagesize=letter, leftMargin=50, rightMargin=50, topMargin=45, bottomMargin=45,
                      title=f"CV {nombre}".strip(), author=nombre, lang="es-MX").build(partes)
    salida.seek(0)
    return salida
