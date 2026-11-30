"""Cookidoo client lifecycle management."""

from __future__ import annotations

import logging
import os
import ssl
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import AsyncIterator

import aiohttp
from cookidoo_api import Cookidoo, CookidooConfig
from cookidoo_api.helpers import get_localization_options
from cookidoo_api.types import CookidooLocalizationConfig
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


@dataclass
class AppState:
    cookidoo: Cookidoo
    session: aiohttp.ClientSession


def _env(name: str, default: str | None = None) -> str | None:
    value = os.environ.get(name, default)
    if value is None:
        return None
    return value.strip().strip('"').strip("'")


async def _build_config() -> CookidooConfig:
    load_dotenv(_ENV_FILE)

    email = _env("COOKIDOO_EMAIL")
    password = _env("COOKIDOO_PASSWORD")
    if not email or not password:
        raise RuntimeError(
            "COOKIDOO_EMAIL and COOKIDOO_PASSWORD must be set "
            "(via environment variables or .env file)"
        )

    country_code = _env("COOKIDOO_COUNTRY_CODE", "ch") or "ch"
    language = _env("COOKIDOO_LANGUAGE")
    explicit_url = _env("COOKIDOO_URL")

    if explicit_url and language:
        localization = CookidooLocalizationConfig(
            country_code=country_code,
            language=language,
            url=explicit_url,
        )
    else:
        options = await get_localization_options(
            country=country_code,
            language=language,
        )
        if not options and language:
            # e.g. pl-PL → fall back to country-only discovery (pl)
            options = await get_localization_options(country=country_code)
        if not options:
            raise RuntimeError(
                f"No Cookidoo localization for country={country_code!r} "
                f"language={language!r}"
            )
        localization = options[0]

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
    cfg = await _build_config()
    ssl_ctx = _build_ssl_context()
    # Cross-domain cookies are required for the OAuth2 / CIAM redirect chain.
    session = aiohttp.ClientSession(
        cookie_jar=aiohttp.CookieJar(unsafe=True),
        connector=aiohttp.TCPConnector(ssl=ssl_ctx),
    )
    try:
        cookidoo = Cookidoo(session, cfg)
        logger.info(
            "Logging in to Cookidoo as %s (%s/%s)",
            cfg.email,
            cfg.localization.country_code,
            cfg.localization.language,
        )
        await cookidoo.login()
        logger.info("Cookidoo login successful")
        yield AppState(cookidoo=cookidoo, session=session)
    finally:
        await session.close()
