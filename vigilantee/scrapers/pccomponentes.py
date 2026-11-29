from .base import BaseScraper


class ScraperPcComponentes(BaseScraper):
    tienda = "pccomponentes"
    nombre_selectors = ('[itemprop="name"]', "h1#main-title", "h1")
    precio_selectors = (
        "#precio-main",
        '[itemprop="price"]',
        ".precio-main",
        "[data-price]",
        ".price",
    )
