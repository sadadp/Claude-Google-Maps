"""Copy de WhatsApp compartido por importar_maps.py y reescribir_mensajes.py.

Estructura (se mandan seguidos al mismo chat):
  m1  rompehielos con un dato real del perfil (se escribe por negocio)
  m2  link al preview + aclaración corta: es un ejemplo y se personaliza todo
  m3  precio $600 con dominio incluido + pregunta fácil de contestar (micro-compromiso)
  seg seguimiento a las 48 h, también cierra con pregunta corta
Pasado por humanizer: frases cortas, sin tono de vendedor, sin promesas de clientes.
"""

NEGOCIO = {"dentista": "su consultorio", "consultorio": "su consultorio", "veterinaria": "su veterinaria",
           "barberia": "su barbería", "estetica": "su estética", "mecanico": "su taller",
           "gimnasio": "su gym", "restaurante": "su lugar"}
QR = {"restaurante": "para las mesas o Instagram"}

M2 = [
    "Les armé un ejemplo de cómo se vería {neg} en internet: {{link}}\nEs solo un preview. Se puede cambiar todo a su gusto: colores, textos y fotos, las suyas o las de su Google Maps.",
    "Les preparé una muestra rápida, nomás para que vean la idea: {{link}}\nNo es la versión final. La dejamos a su gusto, con sus colores, sus textos y sus fotos o las de su perfil de Google.",
]
M3 = [
    "Ya publicada, con su propio dominio y su código QR {qr}, sale en $600 todo incluido y queda en 48 hrs. ¿Quieren que se las arme con sus fotos para que la vean con su info real?",
    "Lista y publicada con dominio propio y QR {qr} son $600, todo incluido, y queda en 48 hrs. ¿Les cambio algo del diseño o se las paso ya con su info real?",
]
SEG = [
    "¿Qué tal? ¿Alcanzaron a ver el ejemplo? Si algún color o detalle no les latió, me dicen y lo cambio. ¿Se las paso con sus fotos?",
    "Hola de nuevo, nomás para saber si vieron la página. ¿Prefieren otros colores o así les gusta?",
]
# De "ustedes" a "usted" para doctores y trato formal
USTED = [("Les ", "Le "), ("les ", "le "), ("vean", "vea"), ("Quieren", "Quiere"), ("se las", "se la"), ("Se las", "Se la"),
         ("Alcanzaron", "Alcanzó"), ("me dicen", "me dice"), ("Prefieren", "Prefiere"), ("vieron", "vio"),
         ("les gusta", "le gusta"), ("les latió", "le latió")]


def secuencia(giro, k, usted=False):
    """m2, m3 y seg para el k-ésimo negocio (rota variantes para que no se repitan)."""
    s = {"m2": M2[k % 2].format(neg=NEGOCIO.get(giro, "su negocio")),
         "m3": M3[k % 2].format(qr=QR.get(giro, "para imprimir o subir a Instagram")),
         "seg": SEG[k % 2]}
    if usted:
        for a, b in USTED:
            s = {kk: v.replace(a, b) for kk, v in s.items()}
    return s


def nombre_corto(nombre):
    """Quita la cola de SEO de los nombres de Maps: 'Dental X | Implantes - Puebla (Sucursal)' -> 'Dental X'."""
    import re
    n = re.split(r"\s+[|I•·–—-]\s+|\s*\(|\s*,\s+", nombre.strip())[0].strip()
    return n if len(n) >= 3 else nombre.strip()
