"""
Fracttal API Client
-------------------
- OAuth2 Client Credentials con Basic Auth (según doc oficial)
- Paginación automática (100 registros por página)
- Rate limiting (≤ 180 req/min, margen bajo el límite de 200)
- Retries con backoff exponencial ante 429 / 5xx
- Refresh token automático
"""

import os
import time
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Generator, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# URLs — app.fracttal.com funciona con tu cuenta actual.
# Puedes sobreescribir en .env si cambia.
# ─────────────────────────────────────────────────────────────
BASE_URL      = os.getenv("FRACTTAL_BASE_URL",      "https://app.fracttal.com/api")
TOKEN_URL     = os.getenv("FRACTTAL_TOKEN_URL",      "https://app.fracttal.com/oauth/token")
CLIENT_KEY    = os.getenv("FRACTTAL_CLIENT_KEY",     "")
CLIENT_SECRET = os.getenv("FRACTTAL_CLIENT_SECRET",  "")

PAGE_SIZE = 100
MAX_REQ_PER_MIN = 180
MIN_INTERVAL_S = 60.0 / MAX_REQ_PER_MIN
MAX_RETRIES = 5
BACKOFF_BASE_S = 2.0


class FracttalClient:
    def __init__(self):
        self._token: Optional[str] = None
        self._token_expires_at: Optional[datetime] = None
        self._refresh_token: Optional[str] = None
        self._last_request_time: float = 0.0
        self._session = requests.Session()

    # ------------------------------------------------------------------ auth

    def _fetch_token(self) -> None:
        """
        Obtiene token usando Basic Auth:
            curl -X POST -u "clave:secreto" .../oauth/token -d grant_type=client_credentials
        """
        resp = self._session.post(
            TOKEN_URL,
            data={"grant_type": "client_credentials"},
            auth=(CLIENT_KEY, CLIENT_SECRET),
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        self._token = data["access_token"]
        self._refresh_token = data.get("refresh_token")
        expires_in = int(data.get("expires_in", 7200))
        self._token_expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=expires_in - 60
        )
        logger.info("Token obtenido — expira en %ds", expires_in)

    def _refresh_access_token(self) -> None:
        """Renueva el token usando refresh_token; si falla, pide uno nuevo."""
        if not self._refresh_token:
            self._fetch_token()
            return
        try:
            resp = self._session.post(
                TOKEN_URL,
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self._refresh_token,
                },
                auth=(CLIENT_KEY, CLIENT_SECRET),
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            self._token = data["access_token"]
            self._refresh_token = data.get("refresh_token", self._refresh_token)
            expires_in = int(data.get("expires_in", 7200))
            self._token_expires_at = datetime.now(timezone.utc) + timedelta(
                seconds=expires_in - 60
            )
            logger.info("Token renovado — expira en %ds", expires_in)
        except Exception as exc:
            logger.warning("Refresh falló (%s), obteniendo token nuevo", exc)
            self._fetch_token()

    def _ensure_token(self) -> None:
        if self._token is None or self._token_expires_at is None:
            self._fetch_token()
        elif datetime.now(timezone.utc) >= self._token_expires_at:
            self._refresh_access_token()

    def _headers(self) -> Dict[str, str]:
        self._ensure_token()
        return {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }

    # --------------------------------------------------------- rate limiting

    def _throttle(self) -> None:
        elapsed = time.monotonic() - self._last_request_time
        wait = MIN_INTERVAL_S - elapsed
        if wait > 0:
            time.sleep(wait)
        self._last_request_time = time.monotonic()

    # ------------------------------------------------------------------- GET

    def get(
        self, endpoint: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        url = f"{BASE_URL}{endpoint}" if endpoint.startswith("/") else endpoint
        params = params or {}

        for attempt in range(1, MAX_RETRIES + 1):
            self._throttle()
            try:
                resp = self._session.get(
                    url, headers=self._headers(), params=params, timeout=30
                )

                if resp.status_code == 401:
                    logger.warning("401 — token expirado, renovando…")
                    self._token = None
                    if attempt < MAX_RETRIES:
                        continue

                if resp.status_code == 429:
                    wait = BACKOFF_BASE_S ** attempt
                    logger.warning("429 — esperando %.0fs (intento %d)", wait, attempt)
                    time.sleep(wait)
                    continue

                if resp.status_code in (500, 502, 503, 504):
                    wait = BACKOFF_BASE_S ** attempt
                    logger.warning(
                        "%d — esperando %.0fs (intento %d)",
                        resp.status_code, wait, attempt,
                    )
                    time.sleep(wait)
                    continue

                resp.raise_for_status()
                return resp.json()

            except requests.exceptions.ConnectionError as exc:
                wait = BACKOFF_BASE_S ** attempt
                logger.warning(
                    "ConnectionError — esperando %.0fs (intento %d): %s",
                    wait, attempt, exc,
                )
                if attempt == MAX_RETRIES:
                    raise
                time.sleep(wait)

        raise RuntimeError(f"GET {url} falló tras {MAX_RETRIES} intentos")

    # ----------------------------------------------------------- paginación

    def get_all(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        page_size: int = PAGE_SIZE,
    ) -> List[Dict[str, Any]]:
        """Descarga todas las páginas y devuelve la lista completa."""
        params = dict(params or {})
        params["limit"] = page_size
        records: List[Dict[str, Any]] = []
        start = 0

        while True:
            params["start"] = start
            data = self.get(endpoint, params)

            page = data.get("data", [])
            if not isinstance(page, list):
                page = [page] if page else []

            records.extend(page)
            total = data.get("total", len(records))

            logger.info(
                "%s  start=%d  página=%d  total=%d", endpoint, start, len(page), total
            )

            if not page or len(records) >= total:
                break

            start += page_size

        return records

    def iter_pages(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        page_size: int = PAGE_SIZE,
    ) -> Generator[List[Dict[str, Any]], None, None]:
        """Generador: yield página a página."""
        params = dict(params or {})
        params["limit"] = page_size
        start = 0

        while True:
            params["start"] = start
            data = self.get(endpoint, params)

            page = data.get("data", [])
            if not isinstance(page, list):
                page = [page] if page else []

            if not page:
                break

            yield page

            total = data.get("total", 0)
            start += page_size
            if start >= total:
                break