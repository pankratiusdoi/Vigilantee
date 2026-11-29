from .base import BaseScraper


class ScraperCoolmod(BaseScraper):
    tienda = "coolmod"
    nombre_selectors = ('[itemprop="name"]', "h1.title", "h1")
    precio_selectors = (
        '[itemprop="price"]',
        ".product-price .price",
        ".product__price",
        ".price",
        "[data-price]",
    )
