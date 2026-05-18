"""Cookidoo client lifecycle management."""

from __future__ import annotations

import logging
import os
import ssl
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator

import aiohttp
from cookidoo_api import Cookidoo, CookidooConfig
from cookidoo_api.types import CookidooLocalizationConfig
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


@dataclass
class AppState:
    cookidoo: Cookidoo
    session: aiohttp.ClientSession


def _build_config() -> CookidooConfig:
    load_dotenv()

    email = os.environ.get("COOKIDOO_EMAIL")
    password = os.environ.get("COOKIDOO_PASSWORD")
    if not email or not password:
        raise RuntimeError(
            "COOKIDOO_EMAIL and COOKIDOO_PASSWORD must be set "
            "(via environment variables or .env file)"
        )

    country_code = os.environ.get("COOKIDOO_COUNTRY_CODE", "ch")
    language = os.environ.get("COOKIDOO_LANGUAGE", "de-CH")
    url = os.environ.get(
        "COOKIDOO_URL", f"https://cookidoo.{country_code}/foundation/{language}"
    )

    localization = CookidooLocalizationConfig(
        country_code=country_code,
        language=language,
        url=url,
    )

    return CookidooConfig(
        localization=localization,
        email=email,
        password=password,
    )


def _build_ssl_context() -> ssl.SSLContext:
    """Build an SSL context that works with Cookidoo's certificate chain.

    The Vorwerk/Cookidoo server uses a CA cert missing the key usage extension,
    which Python 3.13+ rejects by default.
    """
    ctx = ssl.create_default_context()
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return ctx


@asynccontextmanager
async def cookidoo_lifespan(server) -> AsyncIterator[AppState]:  # noqa: ANN001
    """Manage the Cookidoo client session lifecycle."""
    cfg = _build_config()
    ssl_ctx = _build_ssl_context()
    connector = aiohttp.TCPConnector(ssl=ssl_ctx)
    session = aiohttp.ClientSession(connector=connector)
    try:
        cookidoo = Cookidoo(session, cfg)
        logger.info("Logging in to Cookidoo as %s", cfg.email)
        await cookidoo.login()
        logger.info("Cookidoo login successful")
        yield AppState(cookidoo=cookidoo, session=session)
    finally:
        await session.close()
