from .base import BaseScraper


class ScraperPcBox(BaseScraper):
    tienda = "pcbox"
    nombre_selectors = ('[itemprop="name"]', "h1.product-name", "h1")
    precio_selectors = (
        '[itemprop="price"]',
        ".product-price .price",
        ".price--large",
        ".price",
        "[data-price]",
    )
