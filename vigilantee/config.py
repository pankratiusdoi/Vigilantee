import json
from pathlib import Path

DEFAULT_CONFIG = Path("config/productos.json")


def cargar_config(ruta: Path | str = DEFAULT_CONFIG) -> dict:
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(
            f"No existe {ruta}. Copia config/productos.example.json a config/productos.json "
            "y añade las URLs que quieras vigilar."
        )
    config = json.loads(ruta.read_text(encoding="utf-8"))
    productos = config.get("productos")
    if not isinstance(productos, list) or not productos:
        raise ValueError("El archivo de configuración debe contener una lista no vacía en 'productos'.")
    for item in productos:
        if "url" not in item or "tienda" not in item:
            raise ValueError(f"Cada producto necesita 'url' y 'tienda': {item}")
    return config
