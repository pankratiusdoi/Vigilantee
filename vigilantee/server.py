import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from .config import DEFAULT_CONFIG, cargar_config
from .db import DEFAULT_DB, conectar, historial, inicializar, ultimos_precios
from .scrapers import tienda_desde_url

app = FastAPI(title="Vigilantee", version="0.1.0")
templates = Jinja2Templates(directory="templates")


def _db():
    con = conectar(DEFAULT_DB)
    inicializar(con)
    return con


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    con = _db()
    productos = ultimos_precios(con)
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"productos": productos},
    )


@app.get("/api/productos")
def api_productos():
    con = _db()
    return ultimos_precios(con)


@app.get("/api/historial")
def api_historial(url: str = Query(...)):
    con = _db()
    datos = historial(con, url)
    if not datos:
        raise HTTPException(status_code=404, detail="Sin datos para esa URL")
    return datos


@app.post("/watch")
def watch(payload: dict):
    url = payload.get("url")
    if not url:
        raise HTTPException(status_code=400, detail="Falta 'url'")
    tienda = payload.get("tienda") or tienda_desde_url(url)
    if not tienda:
        raise HTTPException(status_code=400, detail="Tienda no reconocida; añade 'tienda' al cuerpo")
    config_path = Path(DEFAULT_CONFIG)
    try:
        config = cargar_config(config_path)
    except FileNotFoundError:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config = {"productos": []}
    if any(p["url"] == url for p in config["productos"]):
        return {"ok": True, "mensaje": "La URL ya estaba vigilada"}
    config["productos"].append({"tienda": tienda, "url": url})
    config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "mensaje": f"Añadido a la vigilancia ({tienda})"}
