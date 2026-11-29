import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .models import Producto

DEFAULT_DB = Path("data/precios.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS precios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL,
    tienda TEXT NOT NULL,
    nombre TEXT NOT NULL,
    precio REAL,
    moneda TEXT NOT NULL DEFAULT 'EUR',
    stock INTEGER,
    fecha TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_precios_url_fecha ON precios (url, fecha);
"""


def conectar(ruta: Path | str = DEFAULT_DB) -> sqlite3.Connection:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(ruta)
    con.row_factory = sqlite3.Row
    return con


def inicializar(con: sqlite3.Connection) -> None:
    con.executescript(SCHEMA)
    con.commit()


def guardar(con: sqlite3.Connection, producto: Producto) -> None:
    con.execute(
        "INSERT INTO precios (url, tienda, nombre, precio, moneda, stock, fecha) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            producto.url,
            producto.tienda,
            producto.nombre,
            producto.precio,
            producto.moneda,
            None if producto.stock is None else int(producto.stock),
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
        ),
    )
    con.commit()


def historial(con: sqlite3.Connection, url: str) -> list[dict]:
    filas = con.execute(
        "SELECT url, tienda, nombre, precio, moneda, stock, fecha FROM precios WHERE url = ? ORDER BY fecha",
        (url,),
    ).fetchall()
    return [dict(f) for f in filas]


def ultimos_precios(con: sqlite3.Connection) -> list[dict]:
    filas = con.execute(
        """
        SELECT p.url, p.tienda, p.nombre, p.precio, p.moneda, p.stock, p.fecha,
               (SELECT precio FROM precios q
                 WHERE q.url = p.url AND q.fecha < p.fecha AND q.precio IS NOT NULL
                 ORDER BY q.fecha DESC LIMIT 1) AS precio_anterior
        FROM precios p
        JOIN (SELECT url, MAX(fecha) AS fecha FROM precios GROUP BY url) ult
          ON ult.url = p.url AND ult.fecha = p.fecha
        ORDER BY p.tienda, p.nombre
        """
    ).fetchall()
    return [dict(f) for f in filas]


def urls_vigiladas(con: sqlite3.Connection) -> list[str]:
    return [f["url"] for f in con.execute("SELECT DISTINCT url FROM precios")]
