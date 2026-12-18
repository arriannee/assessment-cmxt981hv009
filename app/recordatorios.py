"""Recordatorios de pago que reciben los apoderados por correo."""

import sqlite3
from datetime import date, timedelta

AVISO_PREVIO = timedelta(days=3)
ATRASO_MAXIMO = timedelta(days=30)

CONSULTA = """
    SELECT c.id AS cuota_id,
           ap.nombre AS apoderado,
           ap.email,
           al.nombre AS alumno,
           co.nombre AS colegio,
           co.remitente,
           co.link_pago,
           c.periodo,
           c.monto_clp,
           c.vencimiento
      FROM cuotas c
      JOIN alumnos al ON al.id = c.alumno_id
      JOIN apoderados ap ON ap.id = al.apoderado_id
      JOIN colegios co ON co.id = al.colegio_id
     WHERE c.estado = 'pendiente'
       AND c.vencimiento BETWEEN ? AND ?
     ORDER BY ap.nombre, c.vencimiento, al.nombre
"""


def recordatorios_para(conn: sqlite3.Connection, fecha: date) -> list[dict]:
    """Un correo por apoderado con las cuotas que corresponde recordar."""
    filas = conn.execute(CONSULTA, (fecha - ATRASO_MAXIMO, fecha + AVISO_PREVIO))
    correos = {}

    for fila in filas:
        datos = dict(fila)
        email = datos.pop("email")
        apoderado = datos.pop("apoderado")
        cuota = {
            **datos,
            "tipo": "por_vencer" if fila["vencimiento"] >= fecha else "vencida",
        }

        correo = correos.setdefault(
            email,
            {"apoderado": apoderado, "email": email, "cuotas": []},
        )
        correo["cuotas"].append(cuota)

    return list(correos.values())
