import argparse
import random
import time
from pathlib import Path

from .config import cargar_config
from .db import DEFAULT_DB, conectar, guardar, inicializar
from .scrapers import obtener_scraper

PAUSA_MIN = 3.0
PAUSA_MAX = 8.0


def ejecutar(ruta_config: Path | str, ruta_db: Path | str = DEFAULT_DB) -> int:
    config = cargar_config(ruta_config)
    con = conectar(ruta_db)
    inicializar(con)
    guardados = 0
    for item in config["productos"]:
        try:
            scraper = obtener_scraper(item["tienda"])
            producto = scraper.scrape(item["url"])
            guardar(con, producto)
            guardados += 1
            precio = f"{producto.precio:.2f} {producto.moneda}" if producto.precio is not None else "sin precio"
            print(f"[OK] {producto.tienda}: {producto.nombre} -> {precio}")
        except Exception as error:
            print(f"[ERROR] {item['tienda']} {item['url']}: {error}")
        time.sleep(random.uniform(PAUSA_MIN, PAUSA_MAX))
    return guardados


def main() -> None:
    parser = argparse.ArgumentParser(description="Vigilantee: captura de precios semanal")
    parser.add_argument("--config", default="config/productos.json", help="Ruta al JSON de productos")
    parser.add_argument("--db", default=str(DEFAULT_DB), help="Ruta a la base de datos SQLite")
    argumentos = parser.parse_args()
    guardados = ejecutar(argumentos.config, argumentos.db)
    print(f"Guardados {guardados} precios.")


if __name__ == "__main__":
    main()
