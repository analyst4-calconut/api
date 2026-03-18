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
from urllib.parse import quote

import requests
from fracttal_client import FracttalClient

# Forzar UTF-8 en consola Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")

ENDPOINTS = {
    "UBICACIONES":       ("/items/",              {"item_type": 1}),
    "EQUIPOS":           ("/items/",              {"item_type": 2}),
    "RRHH":              ("/personnel/",           {}),          # doc: /personnel/{code}
    "TERCEROS":          ("/third_parties/",       {}),
    "TAREAS_PENDIENTES": ("/tasks_todo/",          {}),
    "SOLICITUDES":       ("/work_requests/",       {}),
    "OT":                ("/work_orders/",         {}),
}


def main():
    client = FracttalClient()

    print("\n" + "=" * 60)
    print("  TEST DE CONEXIÓN — FRACTTAL API")
    print("=" * 60)

    # ──────────────────────────────────────────────
    # 1. Obtener token OAuth2 con Basic Auth
    # ──────────────────────────────────────────────
    try:
        from dotenv import load_dotenv
        load_dotenv()

        token_url     = os.getenv("FRACTTAL_TOKEN_URL", "https://app.fracttal.com/oauth/token")
        client_key    = os.getenv("FRACTTAL_CLIENT_KEY")
        client_secret = os.getenv("FRACTTAL_CLIENT_SECRET")

        if not client_key or not client_secret:
            print("\nERROR: Faltan FRACTTAL_CLIENT_KEY o FRACTTAL_CLIENT_SECRET en .env")
            return

        raw = requests.post(
            token_url,
            data={"grant_type": "client_credentials"},
            auth=(client_key, client_secret),
            timeout=15,
        )

        print(f"\nToken endpoint URL    : {token_url}")
        print(f"Token endpoint status : {raw.status_code}")
        print(f"Token endpoint response: {raw.text[:400]}")

        if raw.status_code != 200:
            print("\nERROR: No se pudo obtener token.")
            print("  - Verifica que FRACTTAL_CLIENT_KEY y FRACTTAL_CLIENT_SECRET son correctos.")
            print("  - Verifica que el consumidor OAuth (api_lectura) está activo en Fracttal One.")
            print("  - Verifica que tiene un grupo de permisos asignado.")
            return

        token_data = raw.json()
        client._token = token_data["access_token"]
        print("OK Token obtenido correctamente")

        print(f"   access_token : {client._token[:20]}...")
        if "refresh_token" in token_data:
            print(f"   refresh_token: presente")
        if "expires_in" in token_data:
            print(f"   expires_in   : {token_data['expires_in']}s")

    except Exception as e:
        print(f"\nERROR obteniendo token: {e}")
        return

    # ──────────────────────────────────────────────
    # 2. Prueba cada módulo (primera página, limit=2)
    # ──────────────────────────────────────────────
    print("\n--- Prueba de endpoints ---")
    for nombre, (endpoint, params) in ENDPOINTS.items():
        try:
            p = {**params, "limit": 2, "start": 0}
            resp = client.get(endpoint, p)
            total = resp.get("total", "?")
            data  = resp.get("data", [])
            keys  = list(data[0].keys()) if data else []
            print(f"\nOK {nombre}")
            print(f"   total registros : {total}")
            print(f"   campos API      : {keys}")
        except Exception as e:
            print(f"\nERROR {nombre}: {e}")

    # ──────────────────────────────────────────────
    # 3. Prueba wo_execution_times
    #    Endpoint independiente: /wo_execution_times/
    #    Se filtra por wo_folio como query param
    # ──────────────────────────────────────────────
    print("\n--- Tiempos de ejecución (primer folio disponible) ---")
    try:
        ot_resp = client.get("/work_orders/", {"limit": 1, "start": 0})
        ot_data = ot_resp.get("data", [])
        if ot_data:
            folio = ot_data[0].get("wo_folio") or ot_data[0].get("folio")
            if folio:
                # Intentar como endpoint independiente con folio en URL (URL-encoded)
                folio_encoded = quote(str(folio), safe="")
                et_resp = client.get(
                    f"/wo_execution_times/{folio_encoded}",
                    {"limit": 5, "start": 0},
                )
                et_data = et_resp.get("data", [])
                keys = list(et_data[0].keys()) if et_data else []
                print(f"OK WO_EXECUTION_TIMES (folio {folio})")
                print(f"   registros : {len(et_data)}")
                print(f"   campos API: {keys}")
                if et_data:
                    print(f"   ejemplo   : {json.dumps(et_data[0], indent=4, default=str)}")
            else:
                print("WARN  No se encontró campo folio en la respuesta de OT")
        else:
            print("WARN  No hay OTs disponibles")
    except Exception as e:
        print(f"ERROR WO_EXECUTION_TIMES: {e}")

    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    main()