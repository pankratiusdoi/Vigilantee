const BACKEND = "http://localhost:8788";
const TIENDAS = ["coolmod.com", "pccomponentes.com", "pcbox.com", "pcbox.es"];

async function pestañaActiva() {
  const [pestaña] = await browser.tabs.query({ active: true, currentWindow: true });
  return pestaña;
}

document.addEventListener("DOMContentLoaded", async () => {
  const pestaña = await pestañaActiva();
  const url = pestaña ? pestaña.url : "";
  const soportada = TIENDAS.some(d => url.includes(d));
  document.getElementById("url").textContent = soportada ? url : "Abre un producto de Coolmod, PcComponentes o PCBox";
  document.getElementById("vigilar").disabled = !soportada;

  document.getElementById("vigilar").addEventListener("click", async () => {
    const estado = document.getElementById("estado");
    estado.textContent = "Enviando…";
    try {
      const respuesta = await fetch(`${BACKEND}/watch`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      const datos = await respuesta.json();
      estado.textContent = respuesta.ok ? datos.mensaje : `Error: ${datos.detail || respuesta.status}`;
    } catch {
      estado.textContent = "No se pudo conectar con el backend en localhost:8788";
    }
  });
});
