import json

import pytest

from vigilantee.models import Producto
from vigilantee.scrapers import (
    ScraperCoolmod,
    ScraperPcComponentes,
    ScraperPcBox,
    extraer_jsonld,
    obtener_scraper,
    tienda_desde_url,
)
from vigilantee.scrapers.numbers import parse_precio

HTML_JSONLD = """
<html><head>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Product","name":"Placa Base ASUS TUF Gaming B650-PLUS WIFI",
 "offers":{"@type":"Offer","price":"169.90","priceCurrency":"EUR","availability":"https://schema.org/InStock"}}
</script>
</head><body><h1>Placa Base ASUS TUF Gaming B650-PLUS WIFI</h1></body></html>
"""

HTML_JSONLD_GRAFO = """
<html><head>
<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[
 {"@type":"WebPage","name":"Ficha"},
 {"@type":"Product","name":"AMD Ryzen 7 7800X3D",
  "offers":{"@type":"Offer","price":"429,95","priceCurrency":"EUR","availability":"https://schema.org/InStock"}}]}
</script>
</head><body></body></html>
"""

HTML_SELECTORES = """
<html><body>
<h1>Cooler Master Hyper 212</h1>
<div class="product-price"><span class="price">39,95&nbsp;€</span></div>
</body></html>
"""


def test_parse_precio_formatos_españoles():
    assert parse_precio("1.299,95 €") == 1299.95
    assert parse_precio("39,95 €") == 39.95
    assert parse_precio("169.90") == 169.90
    assert parse_precio("2.500") == 2500.0
    assert parse_precio("Agotado") is None
    assert parse_precio("") is None


def test_extraer_jsonld_producto_simple():
    dato = extraer_jsonld(HTML_JSONLD)
    assert dato["name"] == "Placa Base ASUS TUF Gaming B650-PLUS WIFI"


def test_extraer_jsonld_en_grafo():
    dato = extraer_jsonld(HTML_JSONLD_GRAFO)
    assert dato["name"] == "AMD Ryzen 7 7800X3D"


def test_parse_coolmod_jsonld():
    producto = ScraperCoolmod().parse(HTML_JSONLD, "https://www.coolmod.com/x/precio/")
    assert producto.tienda == "coolmod"
    assert producto.precio == 169.90
    assert producto.moneda == "EUR"
    assert producto.stock is True


def test_parse_pccomponentes_jsonld_coma_decimal():
    producto = ScraperPcComponentes().parse(HTML_JSONLD_GRAFO, "https://www.pccomponentes.com/amd-ryzen-7-7800x3d")
    assert producto.precio == 429.95
    assert producto.nombre == "AMD Ryzen 7 7800X3D"


def test_parse_pcbox_fallback_selectores():
    producto = ScraperPcBox().parse(HTML_SELECTORES, "https://www.pcbox.com/cooler-master-hyper-212")
    assert producto.nombre == "Cooler Master Hyper 212"
    assert producto.precio == 39.95


def test_obtener_scraper_valida_tienda():
    assert isinstance(obtener_scraper("PCBox"), ScraperPcBox)
    with pytest.raises(ValueError):
        obtener_scraper("amazon")


def test_tienda_desde_url():
    assert tienda_desde_url("https://www.pccomponentes.com/x") == "pccomponentes"
    assert tienda_desde_url("https://example.com/x") is None


def test_producto_dataclass():
    producto = Producto(url="u", tienda="coolmod", nombre="n", precio=None)
    assert producto.stock is None
