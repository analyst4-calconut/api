"""
test_connection.py
------------------
Prueba la conexión a la API de Fracttal y muestra una muestra de cada módulo.
Ejecutar: python test_connection.py
"""

import json
import logging
import sys
import os
import requests
from fracttal_client import FracttalClient

# Forzar UTF-8 en consola Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")

ENDPOINTS = {
    "UBICACIONES":       ("/items/",          {"item_type": 1}),
    "EQUIPOS":           ("/items/",          {"item_type": 2}),
    "RRHH":              ("/human_resources/", {}),
    "TERCEROS":          ("/third_parties/",  {}),
    "TAREAS_PENDIENTES": ("/tasks_todo/",     {}),
    "SOLICITUDES":       ("/work_requests/",  {}),
    "OT":                ("/work_orders/",    {}),
}


def main():
    client = FracttalClient()

    print("\n" + "=" * 60)
    print("  TEST DE CONEXIÓN — FRACTTAL API")
    print("=" * 60)

    # 1. Token — mostrar respuesta raw para debug
    try:
        from dotenv import load_dotenv
        load_dotenv()
        raw = requests.post(
            os.getenv("FRACTTAL_TOKEN_URL"),
            data={
                "grant_type":    "client_credentials",
                "client_id":     os.getenv("FRACTTAL_CLIENT_KEY"),
                "client_secret": os.getenv("FRACTTAL_CLIENT_SECRET"),
            },
            timeout=15,
        )
        print(f"\nToken endpoint status : {raw.status_code}")
        print(f"Token endpoint response: {raw.text[:400]}")
        if raw.status_code != 200:
            print("\nERROR: No se pudo obtener token. Verifica credenciales y que Fracttal Hub este activado.")
            return
        client._token = raw.json()["access_token"]
        print("OK Token obtenido")
    except Exception as e:
        print(f"\nERROR obteniendo token: {e}")
        return

    # 2. Prueba cada módulo (solo primera página, limit=2)
    for nombre, (endpoint, params) in ENDPOINTS.items():
        try:
            p = {**params, "limit": 2, "start": 0}
            resp = client.get(endpoint, p)
            total = resp.get("total", "?")
            data  = resp.get("data", [])
            keys  = list(data[0].keys()) if data else []
            print(f"\n{'OK'} {nombre}")
            print(f"   total registros : {total}")
            print(f"   campos API      : {keys}")
        except Exception as e:
            print(f"\nERROR {nombre}: {e}")

    # 3. Prueba execution_times con el primer folio de OT que encontremos
    print("\n--- Tiempos de ejecución (primer folio disponible) ---")
    try:
        ot_resp = client.get("/work_orders/", {"limit": 1, "start": 0})
        ot_data = ot_resp.get("data", [])
        if ot_data:
            folio = ot_data[0].get("wo_folio") or ot_data[0].get("folio")
            if folio:
                et_resp = client.get(f"/work_orders/{folio}/execution_times")
                et_data = et_resp.get("data", [])
                keys = list(et_data[0].keys()) if et_data else []
                print(f"OK EXECUTION_TIMES (folio {folio})")
                print(f"   campos API: {keys}")
                if et_data:
                    print(f"   ejemplo   : {json.dumps(et_data[0], indent=4, default=str)}")
            else:
                print("WARN  No se encontró campo folio en la respuesta de OT")
        else:
            print("WARN  No hay OTs disponibles")
    except Exception as e:
        print(f"ERROR EXECUTION_TIMES: {e}")

    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    main()
