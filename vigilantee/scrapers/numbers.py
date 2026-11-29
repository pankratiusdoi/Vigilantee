import re


def parse_precio(texto: str | None) -> float | None:
    if not texto:
        return None
    limpio = re.sub(r"[^\d,\.]", "", texto.replace("\xa0", " ")).strip()
    if not limpio:
        return None
    if "," in limpio and "." in limpio:
        if limpio.rfind(",") > limpio.rfind("."):
            limpio = limpio.replace(".", "").replace(",", ".")
        else:
            limpio = limpio.replace(",", "")
    elif "," in limpio:
        partes = limpio.split(",")
        if len(partes) == 2 and len(partes[1]) <= 2:
            limpio = limpio.replace(",", ".")
        else:
            limpio = limpio.replace(",", "")
    elif "." in limpio:
        partes = limpio.split(".")
        if len(partes) == 2 and len(partes[1]) == 3 and partes[0] != "0":
            limpio = limpio.replace(".", "")
    try:
        valor = float(limpio)
    except ValueError:
        return None
    return valor if valor > 0 else None
