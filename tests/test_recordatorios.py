from datetime import date

import pytest

from app.recordatorios import recordatorios_para

FECHA = date(2026, 12, 1)


def de(apoderado, recordatorios):
    return [r for r in recordatorios if r["apoderado"] == apoderado]


def test_cuota_vencida_recibe_recordatorio(conn):
    recordatorios = de("Felipe Araya", recordatorios_para(conn, FECHA))

    assert len(recordatorios) == 1
    assert len(recordatorios[0]["cuotas"]) == 1
    assert recordatorios[0]["cuotas"][0]["tipo"] == "vencida"
    assert recordatorios[0]["cuotas"][0]["link_pago"] == (
        "https://pagos.toku.example/cordillera-azul-puente-alto"
    )


def test_cuota_pagada_no_recibe_recordatorio(conn):
    assert de("Sofía Herrera", recordatorios_para(conn, FECHA)) == []


@pytest.mark.parametrize(
    ("estado", "recibe_correo"),
    [
        ("pendiente", True),
        ("en_proceso", False),
        ("pagada", False),
        ("anulada", False),
    ],
)
def test_solo_cuotas_pendientes_generan_correo(conn, estado, recibe_correo):
    conn.execute("UPDATE cuotas SET estado = ? WHERE id = 29", (estado,))

    recordatorios = de("Paula Muñoz", recordatorios_para(conn, FECHA))

    assert bool(recordatorios) is recibe_correo


def test_apoderado_con_mas_de_dos_alumnos_recibe_un_solo_correo(conn):
    recordatorios = de("Rodrigo Soto", recordatorios_para(conn, FECHA))

    assert len(recordatorios) == 1
    assert recordatorios[0]["email"] == "rodrigo.soto@example.com"
    assert len(recordatorios[0]["cuotas"]) == 3
    assert [cuota["alumno"] for cuota in recordatorios[0]["cuotas"]] == [
        "Emilia Soto",
        "Lucas Soto",
        "Martina Soto",
    ]
    assert {cuota["colegio"] for cuota in recordatorios[0]["cuotas"]} == {
        "Cordillera Azul La Florida",
        "Cordillera Azul Ñuñoa",
    }
