from .base import BaseScraper, ScraperError, extraer_jsonld
from .coolmod import ScraperCoolmod
from .pccomponentes import ScraperPcComponentes
from .pcbox import ScraperPcBox

SCRAPERS = {
    "coolmod": ScraperCoolmod,
    "pccomponentes": ScraperPcComponentes,
    "pcbox": ScraperPcBox,
}

TIENDAS_POR_DOMINIO = {
    "coolmod.com": "coolmod",
    "pccomponentes.com": "pccomponentes",
    "pcbox.com": "pcbox",
    "pcbox.es": "pcbox",
}


def obtener_scraper(tienda: str) -> BaseScraper:
    clave = tienda.strip().lower()
    if clave not in SCRAPERS:
        raise ValueError(f"Tienda desconocida: {tienda}. Válidas: {', '.join(sorted(SCRAPERS))}")
    return SCRAPERS[clave]()


def tienda_desde_url(url: str) -> str | None:
    for dominio, tienda in TIENDAS_POR_DOMINIO.items():
        if dominio in url.lower():
            return tienda
    return None


__all__ = [
    "BaseScraper",
    "ScraperError",
    "ScraperCoolmod",
    "ScraperPcComponentes",
    "ScraperPcBox",
    "extraer_jsonld",
    "obtener_scraper",
    "tienda_desde_url",
]
