from dataclasses import dataclass


@dataclass
class Producto:
    url: str
    tienda: str
    nombre: str
    precio: float | None
    moneda: str = "EUR"
    stock: bool | None = None
