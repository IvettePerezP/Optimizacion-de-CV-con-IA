"""Estadísticas y quejas en Redis (API REST de Upstash, la que conecta Vercel).

Sin las variables de conexión todo el sitio funciona, pero estas dos partes quedan apagadas.
De las revisiones solo se guardan conteos: nunca textos, nombres ni archivos.
"""
import json
import os
import secrets
from datetime import datetime, timedelta, timezone

import requests

URL = (os.getenv("KV_REST_API_URL") or os.getenv("UPSTASH_REDIS_REST_URL") or "").rstrip("/")
TOKEN = os.getenv("KV_REST_API_TOKEN") or os.getenv("UPSTASH_REDIS_REST_TOKEN") or ""
AMBIENTE = os.getenv("VERCEL_ENV") or "local"  # las pruebas no ensucian los números reales
MEXICO = timezone(timedelta(hours=-6))
DIAS = 14
UN_ANO = 365 * 24 * 3600
LETRAS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
SUMAR = """for i = 1, #ARGV, 2 do redis.call('HINCRBY', KEYS[1], ARGV[i], ARGV[i + 1]) end
redis.call('HINCRBY', KEYS[2], ARGV[1], ARGV[2]) redis.call('EXPIRE', KEYS[2], 3456000) return 1"""
sesion = requests.Session()


def activo():
    return bool(URL and TOKEN)


def redis(*comandos):
    r = sesion.post(f"{URL}/pipeline", headers={"Authorization": f"Bearer {TOKEN}"}, json=comandos, timeout=4)
    r.raise_for_status()
    respuestas = r.json()
    error = next((x["error"] for x in respuestas if "error" in x), None)
    if error:
        raise RuntimeError(error)
    return [x["result"] for x in respuestas]


def clave(*partes):
    return ":".join(("mimatucv", AMBIENTE, *partes))


def hoy():
    return datetime.now(MEXICO).date()


# ---------- Estadísticas ----------

def contar(tipo, detalle):
    """Suma 1 al tipo de uso y, si hay, los demás totales. El primero también se cuenta por día."""
    argumentos = [tipo, 1]
    for campo, valor in detalle.items():
        argumentos += [campo, valor]
    redis(["EVAL", SUMAR, 2, clave("totales"), clave("dia", hoy().isoformat()), *argumentos])


def estadisticas():
    fechas = [hoy() - timedelta(days=n) for n in range(DIAS - 1, -1, -1)]
    totales, *dias = redis(["HGETALL", clave("totales")], *(["HGETALL", clave("dia", f.isoformat())] for f in fechas))

    def a_dict(lista):
        return {k: int(v) for k, v in zip(lista[::2], lista[1::2])}

    t = a_dict(totales)
    n = t.get("cv", 0)
    fallas = sorted(((v, k[7:]) for k, v in t.items() if k.startswith("accion:")), reverse=True)[:5]
    return {
        "totales": {k: t.get(k, 0) for k in ("cv", "vacantes", "linkedin", "textos", "word")},
        # Con pocos CV, un promedio podría revelar el resultado de una persona
        "promedio": round(t.get("puntaje", 0) / n) if n >= 10 else None,
        "areas": {k[5:]: round(v / n) for k, v in t.items() if k.startswith("area:")} if n >= 10 else {},
        "fallas": [{"texto": texto, "porcentaje": round(100 * v / n)} for v, texto in fallas] if n >= 10 else [],
        "dias": [{"fecha": f.isoformat(), "usos": sum(a_dict(d).values())} for f, d in zip(fechas, dias)],
        "hora": datetime.now(MEXICO).strftime("%H:%M:%S"),
    }


# ---------- Quejas ----------

def guardar_queja(tipo, mensaje, contacto):
    folio = "MIMA-" + "".join(secrets.choice(LETRAS) for _ in range(12))
    queja = {"folio": folio, "tipo": tipo, "mensaje": mensaje, "contacto": contacto,
             "fecha": datetime.now(MEXICO).strftime("%Y-%m-%d %H:%M"), "respuesta": ""}
    redis(["SET", clave("queja", folio), json.dumps(queja), "EX", UN_ANO], ["LPUSH", clave("quejas"), folio],
          ["LTRIM", clave("quejas"), 0, 999])
    return folio


def leer_queja(folio):
    dato = redis(["GET", clave("queja", folio)])[0]
    return json.loads(dato) if dato else None


def listar_quejas():
    folios = redis(["LRANGE", clave("quejas"), 0, 199])[0]
    if not folios:
        return []
    return [json.loads(q) for q in redis(["MGET", *(clave("queja", f) for f in folios)])[0] if q]


def responder_queja(folio, respuesta):
    queja = leer_queja(folio)
    if not queja:
        return False
    queja["respuesta"] = respuesta
    return bool(redis(["SET", clave("queja", folio), json.dumps(queja), "XX", "KEEPTTL"])[0])
