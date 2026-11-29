# Vigilantee

Seguimiento semanal de precios de componentes de PC en **Coolmod**, **PcComponentes** y **PCBox**, con panel web para Firefox y extensión opcional para vigilar productos desde el navegador.

## Cómo funciona

```
tracker (cron/APScheduler, 1 vez/semana)
   └─▶ scrapers por tienda ─▶ data/precios.db (SQLite)
                                 └─▶ server FastAPI ─▶ dashboard en http://localhost:8788
extensión Firefox ── POST /watch ──▶ añade productos a config/productos.json
```

Cada tienda tiene su propio scraper (`vigilantee/scrapers/`). El parser busca primero el bloque JSON-LD `schema.org/Product` de la ficha (formato que usan estas tiendas) y, si no existe, cae a selectores CSS por tienda. Para resistir bloqueos, las peticiones van con User-Agent de Firefox, reintentos y pausas aleatorias de 3–8 s entre productos.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp config/productos.example.json config/productos.json   # Windows: copy
```

Edita `config/productos.json` con las URLs de los productos que quieras vigilar (`tienda` ∈ `coolmod`, `pccomponentes`, `pcbox`).

## Uso

**Captura manual** (prueba rápida):

```bash
python -m vigilantee.tracker
```

**Panel en Firefox**:

```bash
uvicorn vigilantee.server:app --port 8788
```

Abre `http://localhost:8788` en Firefox: tabla de productos con último precio, variación respecto a la lectura anterior, stock y gráfica de evolución.

**Programación semanal**, elige una:

- *Planificador incluido* (deja este proceso corriendo; scrapea cada lunes a las 09:00 hora de Madrid):
  ```bash
  python -m vigilantee.scheduler
  ```
- *cron* (Linux/macOS), `crontab -e`:
  ```
  0 9 * * 1 cd /ruta/a/Vigilantee && .venv/bin/python -m vigilantee.tracker >> data/tracker.log 2>&1
  ```
- *Programador de tareas* (Windows): tarea semanal (lunes, 09:00) que ejecute `python -m vigilantee.tracker` con "Iniciar en" = carpeta del proyecto.

## Extensión de Firefox

1. Abre `about:debugging#/runtime/this-firefox`.
2. "Cargar complemento temporal…" y selecciona `extension/manifest.json`.
3. Navega a un producto de las tres tiendas y pulsa el botón de Vigilantee: la URL se añade a `config/productos.json` vía `POST http://localhost:8788/watch`.

Requiere el servidor del panel en marcha (`uvicorn` en el puerto 8788). Al ser un complemento temporal, Firefox lo elimina al reiniciar; para instalación permanente firma el paquete con `web-ext sign` o usa Firefox Developer Edition con `xpinstall.signatures.required=false`.

## Notas y límites

- Si alguna ficha carga el precio solo con JavaScript o detrás de Cloudflare, el scraper puede devolver "sin precio"; amplía los selectores de esa tienda en `vigilantee/scrapers/` o usa `playwright` con Firefox headless (`pip install playwright && playwright install firefox`) sustituyendo el `fetch()` de ese scraper.
- Los selectores CSS son puntos de partida: si una tienda cambia su maquetación, ajusta `precio_selectors` / `nombre_selectors` de su scraper.
- Respeta los términos de uso de cada tienda: el script consulta 1 vez por semana con pausas largas; no lo escales más allá.

## Tests

```bash
python -m pytest
```
