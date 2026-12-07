"""Pase de pago único con Checkout Pro de Mercado Pago (API de Orders).

No hay base de datos: el código que recibe la persona trae el número de orden y
una referencia secreta, y cada vez se confirma el pago directo con Mercado Pago.
Sin MP_ACCESS_TOKEN los cobros están apagados y todo el sitio es gratis.
"""
import os
import re
import uuid
from datetime import datetime, timedelta, timezone

import requests

API = "https://api.mercadopago.com/v1/orders"
TOKEN = (os.getenv("MP_ACCESS_TOKEN") or "").strip()
PRECIO = int(os.getenv("PRECIO_PASE_MXN") or 49)
DIAS = int(os.getenv("DIAS_PASE") or 30)
DIAS_PARA_PAGAR = 3  # margen para quien paga en efectivo
CODIGO = re.compile(r"(ORD[A-Z0-9]{8,50})\.(mimatucv-[0-9a-f]{32})")


def activos():
    return bool(TOKEN)


def crear_orden(sitio):
    referencia = f"mimatucv-{uuid.uuid4().hex}"
    monto = f"{PRECIO}.00"
    r = requests.post(
        API,
        headers={"Authorization": f"Bearer {TOKEN}", "X-Idempotency-Key": str(uuid.uuid4())},
        json={
            "type": "online",
            "processing_mode": "manual",
            "total_amount": monto,
            "external_reference": referencia,
            "expiration_time": f"P{DIAS_PARA_PAGAR}D",
            "description": f"Pase MimaTuCV de {DIAS} días",
            "items": [{"title": f"Pase MimaTuCV de {DIAS} días", "quantity": 1, "unit_price": monto}],
            "config": {
                "online": {
                    "success_url": f"{sitio}/precios?pago=listo",
                    "pending_url": f"{sitio}/precios?pago=pendiente",
                    "failure_url": f"{sitio}/precios?pago=error",
                    "auto_return": "approved",
                }
            },
        },
        timeout=20,
    )
    r.raise_for_status()
    orden = r.json()
    return {"url": orden["checkout_url"], "codigo": f"{orden['id']}.{referencia}"}


def estado_pase(codigo):
    """Devuelve 'activo', 'pendiente', 'vencido' o 'invalido'."""
    m = CODIGO.fullmatch(codigo.strip()) if isinstance(codigo, str) else None
    if not m:
        return "invalido"
    r = requests.get(f"{API}/{m[1]}", headers={"Authorization": f"Bearer {TOKEN}"}, timeout=20)
    if r.status_code in (400, 404):
        return "invalido"
    r.raise_for_status()
    orden = r.json()
    if orden.get("external_reference") != m[2]:
        return "invalido"
    if orden.get("status") in ("created", "processing", "action_required"):
        return "pendiente"
    pagado = float(orden.get("total_paid_amount") or 0) >= float(orden["total_amount"])
    if orden.get("status") != "processed" or orden.get("status_detail") != "accredited" or not pagado:
        return "invalido"
    creada = datetime.fromisoformat(orden["created_date"][:19]).replace(tzinfo=timezone.utc)
    vence = creada + timedelta(days=DIAS + DIAS_PARA_PAGAR)
    return "activo" if datetime.now(timezone.utc) < vence else "vencido"
