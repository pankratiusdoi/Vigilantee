import json
import random
import time

import httpx
from bs4 import BeautifulSoup

from ..models import Producto
from .numbers import parse_precio

USER_AGENTS = [
    "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:131.0) Gecko/20100101 Firefox/131.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14.6; rv:130.0) Gecko/20100101 Firefox/130.0",
]

DISPONIBLE = ("instock", "in_stock", "limitedavailability", "instoreonly", "preorder")


def extraer_jsonld(html: str) -> dict | None:
    soup = BeautifulSoup(html, "lxml")
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            datos = json.loads(script.string or "")
        except (json.JSONDecodeError, TypeError):
            continue
        candidatos = [d for d in (datos if isinstance(datos, list) else [datos]) if isinstance(d, dict)]
        indice = 0
        while indice < len(candidatos):
            dato = candidatos[indice]
            indice += 1
            grafo = dato.get("@graph")
            if isinstance(grafo, list):
                candidatos.extend(g for g in grafo if isinstance(g, dict))
            tipos = dato.get("@type", [])
            tipos = [tipos] if isinstance(tipos, str) else list(tipos)
            if any(str(t).lower() == "product" for t in tipos):
                return dato
    return None


def precio_desde_jsonld(dato: dict) -> tuple[float | None, str, bool | None]:
    oferta = dato.get("offers") or {}
    if isinstance(oferta, list):
        oferta = oferta[0] if oferta else {}
    if oferta.get("@type") == "AggregateOffer" or "lowPrice" in oferta:
        precio = parse_precio(str(oferta.get("lowPrice") or oferta.get("price") or ""))
    else:
        precio = parse_precio(str(oferta.get("price") or ""))
    moneda = oferta.get("priceCurrency") or "EUR"
    disponibilidad = str(oferta.get("availability") or "").lower()
    stock = None
    if disponibilidad:
        stock = any(nombre in disponibilidad for nombre in DISPONIBLE)
    return precio, moneda, stock


class ScraperError(RuntimeError):
    pass


class BaseScraper:
    tienda = ""
    nombre_selectors: tuple[str, ...] = ('[itemprop="name"]', "h1")
    precio_selectors: tuple[str, ...] = ('[itemprop="price"]', ".price", "[data-price]")

    def fetch(self, url: str, intentos: int = 3) -> str:
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept-Language": "es-ES,es;q=0.9",
            "Accept": "text/html,application/xhtml+xml",
        }
        ultimo_error: Exception | None = None
        for _ in range(intentos):
            try:
                respuesta = httpx.get(url, headers=headers, follow_redirects=True, timeout=30)
                respuesta.raise_for_status()
                return respuesta.text
            except httpx.HTTPError as error:
                ultimo_error = error
                time.sleep(2 + random.random() * 3)
        raise ScraperError(f"No se pudo descargar {url}: {ultimo_error}")

    def parse(self, html: str, url: str) -> Producto:
        dato = extraer_jsonld(html)
        nombre = None
        precio = None
        moneda = "EUR"
        stock = None
        if dato:
            nombre = dato.get("name")
            precio, moneda, stock = precio_desde_jsonld(dato)
        soup = BeautifulSoup(html, "lxml")
        if not nombre:
            nombre = self._primero(soup, self.nombre_selectors)
        if precio is None:
            precio = self._precio_por_selectores(soup)
        if not nombre:
            raise ScraperError(f"No se encontró el nombre del producto en {url}")
        return Producto(url=url, tienda=self.tienda, nombre=nombre.strip(), precio=precio, moneda=moneda, stock=stock)

    def scrape(self, url: str) -> Producto:
        return self.parse(self.fetch(url), url)

    def _primero(self, soup: BeautifulSoup, selectors: tuple[str, ...]) -> str | None:
        for selector in selectors:
            nodo = soup.select_one(selector)
            if nodo:
                texto = nodo.get("content") or nodo.get_text(" ", strip=True)
                if texto:
                    return str(texto)
        return None

    def _precio_por_selectores(self, soup: BeautifulSoup) -> float | None:
        for selector in self.precio_selectors:
            nodo = soup.select_one(selector)
            if not nodo:
                continue
            precio = parse_precio(nodo.get("content") or nodo.get("data-price") or "")
            if precio is None:
                precio = parse_precio(nodo.get_text(" ", strip=True))
            if precio is not None:
                return precio
        return None
