"""Agrega negocios sin página web desde el CSV/JSONL de gosom/google-maps-scraper.

Uso:  python3 importar_maps.py results.csv      (o results.jsonl)
      python3 build.py

Solo toma negocios reales del archivo: con teléfono, abiertos, en Puebla/Cholula/San Andrés,
4.0+ estrellas y 10+ reseñas, y sin sitio propio (Facebook/Instagram/Linktree no cuentan como sitio).
No inventa datos: servicios genéricos del giro se marcan con "revisar": true para confirmarlos.
"""
import csv, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
csv.field_size_limit(10**9)

ZONA = re.compile(r"puebla|cholula|tlaxcalancingo|andr[eé]s|pedro|momoxpan|lomas de angel[oó]polis", re.I)
REDES = ("facebook.com", "instagram.com", "linktr.ee", "wa.me", "whatsapp.com", "tiktok.com", "fb.me", "linkin.bio")
GIRO_POR_CATEGORIA = [  # (palabras en la categoría de Maps, giro)
    (("dentist", "dental", "odont", "ortodon"), "dentista"),
    (("veterin", "animal hospital", "pet"), "veterinaria"),
    (("barber", "barbería", "barberia"), "barberia"),
    (("mecánic", "mecanic", "auto repair", "taller", "car repair", "llantera", "afinación"), "mecanico"),
    (("estética", "estetica", "salón de belleza", "salon de belleza", "beauty", "uñas", "nail", "spa"), "estetica"),
    (("médico", "medico", "doctor", "clínica", "clinica", "pediatra", "ginec", "psicól", "nutri", "fisioter"), "consultorio"),
    (("gimnasio", "gym", "fitness", "crossfit"), "gimnasio"),
    (("restaurante", "restaurant", "cafetería", "cafeteria", "café", "cafe", "cocina", "taquería", "taqueria", "fonda"), "restaurante"),
]
# Servicios amplios que cualquier negocio del giro ofrece. Se marcan para revisión antes de vender.
SERVICIOS = {
    "dentista": ["Valoración dental", "Limpieza dental", "Resinas y restauración", "Urgencias dentales"],
    "veterinaria": ["Consulta veterinaria", "Vacunación", "Desparasitación", "Cirugía y esterilización"],
    "barberia": ["Corte de cabello", "Arreglo de barba", "Fade y degradado", "Corte infantil"],
    "mecanico": ["Afinación", "Frenos", "Suspensión", "Diagnóstico"],
    "estetica": ["Corte y peinado", "Color y mechas", "Uñas", "Tratamientos capilares"],
    "consultorio": ["Consulta general", "Valoración", "Seguimiento", "Orientación por WhatsApp"],
    "gimnasio": ["Área de pesas", "Cardio", "Clases grupales", "Inscripción y mensualidad"],
    "restaurante": ["Desayunos", "Comida", "Café", "Para llevar"],
}
# Paletas y composición por giro (2 colores + texto; ver CLAUDE.md). Se rotan para que no se repitan.
MARCAS = {
    "dentista": [("swiss", "#FFFFFF", "#0B1220", "#0E7490", "Space Grotesk", "Inter"),
                 ("editorial", "#F6F7F4", "#14201C", "#0F766E", "Fraunces", "Inter"),
                 ("split", "#EEF2F7", "#0F172A", "#2563EB", "Plus Jakarta Sans", "Inter")],
    "veterinaria": [("editorial", "#F7F4EE", "#1C1A17", "#B45309", "Fraunces", "DM Sans"),
                    ("swiss", "#FFFFFF", "#111111", "#15803D", "Syne", "DM Sans")],
    "barberia": [("split", "#121212", "#F1ECE4", "#C08A3E", "Playfair Display", "DM Sans"),
                 ("editorial", "#16130F", "#EFE8DC", "#9F2D20", "Instrument Serif", "Inter")],
    "mecanico": [("swiss", "#F3F3F1", "#111111", "#D97706", "Syne", "Inter"),
                 ("split", "#101214", "#ECEDEE", "#EAB308", "Space Grotesk", "Inter")],
    "estetica": [("editorial", "#FBF6F3", "#2A1F1D", "#B4536A", "Cormorant Garamond", "DM Sans"),
                 ("split", "#F4EFEA", "#1F1B18", "#8A5A44", "Instrument Serif", "Plus Jakarta Sans")],
    "consultorio": [("swiss", "#FFFFFF", "#0F172A", "#0369A1", "Plus Jakarta Sans", "Inter"),
                    ("editorial", "#F5F7F6", "#13201B", "#047857", "Fraunces", "Inter")],
    "gimnasio": [("swiss", "#FFFFFF", "#0A0A0A", "#DC2626", "Syne", "Inter")],
    "restaurante": [("carta", "#F7F1E6", "#22180F", "#9A3412", "Playfair Display", "DM Sans")],
}
ON_CLARO = {"#EAB308", "#C08A3E"}  # acentos claros: texto oscuro encima

M1 = ["Hola, ¿qué tal? Vi su perfil de {c} en Google, {cal} con {res} reseñas. Se nota que la gente sale contenta.",
      "Hola, ¿cómo están? Estaba viendo {c} en Google y traen {cal} con {res} opiniones, muy bien.",
      "¡Hola! Me topé con {c} en Google, {res} reseñas y {cal} de calificación. Eso no se ve diario."]
M2 = ["Me tomé unos minutos y les armé una muestra de cómo se vería su página en el celular, con botón directo a su WhatsApp: {link}",
      "Les preparé una demo rápida de su página en celular, con sus datos y un botón para que les escriban directo: {link}"]
M3 = ["Si les late, se las dejo publicada con su código QR para imprimir o subir a Instagram. Son $600 con su dominio propio incluido y queda lista en 48 hrs. ¿Cómo la ven?",
      "Si les gusta, se las publico con su código QR para el mostrador o Instagram. Son $600 con su dominio propio incluido y queda lista en 48 hrs. ¿Qué dicen?"]
SEG = ["Hola de nuevo, ¿alcanzaron a ver la página? Si quieren otro color o cambiar algo, se los ajusto sin compromiso.",
       "¿Qué tal? Nomás para saber si vieron la demo. Cualquier cambio que quieran, me dicen."]
USTED = {"ustedes": "usted", "les ": "le ", "Les ": "Le ", "se las": "se la", "traen": "tiene", "están": "está",
         "ven?": "ve?", "dicen?": "dice?", "alcanzaron": "alcanzó", "quieren": "quiere", "vieron": "vio",
         "se los": "se lo", "quieran": "quiera", "les escriban": "le escriban", "me dicen": "me dice", "les gusta": "le gusta", "les late": "le late"}


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48]


def leer(path):
    p = Path(path)
    if p.suffix == ".jsonl":
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                r.setdefault("website", r.get("web_site", ""))
                yield r
    else:
        with p.open(encoding="utf-8", newline="") as f:
            yield from csv.DictReader(f)


def tel10(raw):
    d = re.sub(r"\D", "", raw or "")
    if d.startswith("521") and len(d) == 13: d = d[3:]
    elif d.startswith("52") and len(d) == 12: d = d[2:]
    return d if len(d) == 10 else None


def sin_sitio(web):
    web = (web or "").strip().lower()
    return not web or any(r in web for r in REDES)


DIAS = [("lunes", "monday", "Lun"), ("martes", "tuesday", "Mar"), ("miércoles", "wednesday", "Mié"),
        ("jueves", "thursday", "Jue"), ("viernes", "friday", "Vie"), ("sábado", "saturday", "Sáb"), ("domingo", "sunday", "Dom")]


def hora24(t):
    t = t.strip().lower().replace(".", "").replace(" ", " ")
    m = re.match(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|a m|p m)?", t)
    if not m: return None
    h, mi, ap = int(m[1]), m[2] or "00", (m[3] or "").replace(" ", "")
    if ap == "pm" and h < 12: h += 12
    if ap == "am" and h == 12: h = 0
    return f"{h}:{mi}"


def horario(raw):
    """{"lunes": ["9 a.m.–7 p.m."], ...} -> 'Lun-Vie 9:00-19:00, Sáb 9:00-14:00'"""
    try:
        oh = json.loads(raw) if isinstance(raw, str) else (raw or {})
    except json.JSONDecodeError:
        oh = {}
    oh = {k.lower(): v for k, v in oh.items()}
    filas = []
    for es, en, ab in DIAS:
        v = oh.get(es) or oh.get(en)
        if not v: continue
        v = v[0] if isinstance(v, list) else v
        if "24" in v and "hora" in v.lower(): filas.append((ab, "24 horas")); continue
        if "cerrado" in v.lower() or "closed" in v.lower(): continue
        partes = re.split(r"[–-]", v)
        if len(partes) != 2: continue
        a, b = hora24(partes[0]), hora24(partes[1])
        if not a or not b: continue
        # "9–7 p.m." trae am/pm solo al final: aplica la regla al inicio si quedó raro
        filas.append((ab, f"{a}-{b}"))
    if not filas: return "Horario por WhatsApp"
    out, i = [], 0
    while i < len(filas):
        j = i
        while j + 1 < len(filas) and filas[j + 1][1] == filas[i][1]: j += 1
        out.append(f"{filas[i][0]}-{filas[j][0]} {filas[i][1]}" if j > i else f"{filas[i][0]} {filas[i][1]}")
        i = j + 1
    return ", ".join(out)


def main(path):
    pros = json.loads((ROOT / "prospectos.json").read_text(encoding="utf-8"))
    marcas = json.loads((ROOT / "marcas.json").read_text(encoding="utf-8"))
    msgs = json.loads((ROOT / "mensajes.json").read_text(encoding="utf-8"))
    vistos = {p["whatsapp_num"][-10:] for p in pros} | {p["slug"] for p in pros}
    rot, nuevos, desc = {}, [], {"sin_tel": 0, "tiene_sitio": 0, "fuera_zona": 0, "pocas_resenas": 0, "giro": 0, "repetido": 0, "cerrado": 0}
    for r in leer(path):
        t = tel10(r.get("phone"))
        if not t: desc["sin_tel"] += 1; continue
        if not sin_sitio(r.get("website")): desc["tiene_sitio"] += 1; continue
        if "cerrado" in (r.get("status") or "").lower() or "closed" in (r.get("status") or "").lower(): desc["cerrado"] += 1; continue
        if not ZONA.search(r.get("address") or ""): desc["fuera_zona"] += 1; continue
        try: cal, res = float(r.get("review_rating") or 0), int(float(r.get("review_count") or 0))
        except ValueError: cal, res = 0, 0
        if cal < 4.0 or res < 10: desc["pocas_resenas"] += 1; continue
        cat = (r.get("category") or "").lower()
        giro = next((g for kw, g in GIRO_POR_CATEGORIA if any(k in cat for k in kw)), None)
        if not giro: desc["giro"] += 1; continue
        nombre = re.sub(r"\s+", " ", r["title"]).strip()
        slug = slugify(nombre)
        if t in vistos or slug in vistos: desc["repetido"] += 1; continue
        vistos |= {t, slug}
        n = rot.get(giro, 0); rot[giro] = n + 1
        lay, bg, ink, acc, dsp, sans = MARCAS[giro][n % len(MARCAS[giro])]
        marca = {"layout": lay, "bg": bg, "ink": ink, "acc": acc, "display": dsp, "sans": sans}
        if acc in ON_CLARO: marca["on"] = "#111111"
        p = {"slug": slug, "nombre": nombre, "giro": giro, "telefono_display": f"+52 {t[:3]} {t[3:6]} {t[6:]}",
             "whatsapp_num": "521" + t, "direccion": (r.get("address") or "").strip(), "horario": horario(r.get("open_hours")),
             "calificacion": f"{cal:.1f}", "resenas": res, "maps": r.get("link", ""), "revisar": True,
             "servicios" if giro not in ("restaurante", "gimnasio", "barberia") else "items": SERVICIOS[giro]}
        corto = re.sub(r"^(Dra?\.?|Lic\.?|Consultorio|Clínica|Taller)\s+", "", nombre.split(" | ")[0])
        trato = re.match(r"(Dra?\.|Lic\.|Doctor|Doctora)", nombre)
        k = len(nuevos)
        sec = {"m1": M1[k % 3].format(c=corto, cal=p["calificacion"], res=res), "m2": M2[k % 2], "m3": M3[k % 2], "seg": SEG[k % 2]}
        if trato:
            sec["m1"] = f"Hola, {nombre.split(' | ')[0]}, ¿qué tal? Vi su perfil en Google, {p['calificacion']} con {res} reseñas. Se nota que sus pacientes salen contentos."
            for a, b in USTED.items():
                sec = {kk: v.replace(a, b) for kk, v in sec.items()}
        pros.append(p); marcas[slug] = marca; msgs[slug] = sec; nuevos.append(p)
    for f, d in (("prospectos.json", pros), ("marcas.json", marcas), ("mensajes.json", msgs)):
        (ROOT / f).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Agregados: {len(nuevos)} | descartados: {desc}")
    for p in nuevos: print(f"  {p['giro']:<12} {p['nombre']} | {p['telefono_display']} | https://wa.me/{p['whatsapp_num']}")


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
