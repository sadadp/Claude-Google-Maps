# Páginas web por WhatsApp para negocios sin sitio (Puebla y Cholula)

Oferta: página con botón a WhatsApp + código QR, **$600 MXN con dominio propio incluido (primer año)**, entrega en 48 h.
Cobro 50% anticipo / 50% al aprobar. Renovación del dominio desde el 2.º año la paga el cliente (Hostinger .com.mx: $612.99 + IVA/año, dic 2026).
Mercado: negocios de Puebla/Cholula sin sitio propio. Giros: dentista, veterinaria, barberia, estetica, mecanico, consultorio, gimnasio, restaurante.

## Reglas de trabajo (ahorro de tokens)
- Cambios con `Edit` (diff), no `Write` de archivos completos. `Write` solo para archivos nuevos.
- No releer un archivo que no cambió desde la última lectura.
- `grep`/`rg` antes de leer; leer solo el rango que importa (`offset`/`limit`).
- No abrir `demos/` ni `index.html`: son generados. Se editan `templates/`, `build.py` y los JSON.
- Respuestas sin relleno: resultado, archivos tocados, siguiente paso.
- Si `rtk` está instalado, anteponerlo a comandos con salida larga (`rtk git diff`, `rtk ls`).

## Archivos
- `prospectos.json`: fuente de verdad, datos públicos de Google Maps. `servicios` o `items`; precio real al final entre paréntesis, p. ej. `"Café Lotus ($90)"`. `revisar: true` = servicios genéricos del giro, confirmarlos con el cliente antes de publicar.
- `mensajes.json`: por slug `m1` (rompehielos con dato real), `m2` (demo, `{link}`), `m3` (oferta $600 con dominio), `seg` (48 h). Cortos, tono casual, sin mencionar la ciudad, sin guiones largos.
- `marcas.json`: por slug `layout` (editorial | swiss | split | carta), `bg`/`ink`/`acc`, `on` opcional, fuentes `display`/`sans` (parámetros en `FUENTES` de `build.py`).
- `templates/`: `base.html`, `macros.html`, `layouts/*.html`, `panel.html` (panel de ventas con Enviar/Copiar y QR).
- `build.py`: genera `demos/<slug>/index.html`, `index.html` (panel) y `MENSAJES_PARA_ENVIAR.txt`. Textos por giro en `GIROS`.
- `importar_maps.py`: agrega negocios desde el CSV/JSONL de google-maps-scraper (filtra: sin sitio, con teléfono, zona, 4.0+ y 10+ reseñas, sin repetidos).
- `scraper/consultas.txt`: búsquedas por giro y zona para el scraper.

## Flujo para agregar negocios
1. Correr el scraper (abajo) → `results.csv`.
2. `python3 importar_maps.py results.csv` → imprime agregados y enlaces wa.me.
3. `python3 build.py` y revisar 2–3 demos a 390 px de ancho.
4. Publicar (abajo).

## Scraper de Google Maps (gosom/google-maps-scraper, sin API key)
Google Maps está bloqueado desde la nube de Claude: correrlo en la compu de Sada.
Windows (binario de https://github.com/gosom/google-maps-scraper/releases/latest), en PowerShell dentro de la carpeta del repo:
    $env:PLAYWRIGHT_INSTALL_ONLY="1"; .\google-maps-scraper.exe; Remove-Item Env:PLAYWRIGHT_INSTALL_ONLY
    .\google-maps-scraper.exe -input scraper\consultas.txt -results results.csv -lang es -depth 3 -exit-on-inactivity 3m
Linux/Mac con Go: `go run github.com/gosom/google-maps-scraper@latest -input scraper/consultas.txt -results results.csv -lang es -depth 3 -exit-on-inactivity 3m`
`results.csv` no se sube al repo (está en `.gitignore`).

## Publicar
La rama `gh-pages` sirve el sitio: copiar `index.html`, `demos/` y `.nojekyll` y hacer push. Solo con OK de Sada.
El panel lleva `noindex`, pero GitHub Pages es público.

## Diseño (skills en `.claude/skills/`)
- `frontend-design`, `taste`, `ui-ux-pro-max` (offline: `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "<giro> local business" --design-system`), además de `impeccable` del entorno.
- Referencia visual: ColorlibHQ/velora-ui (React/Tailwind; solo como referencia, las demos siguen en HTML estático sin frameworks).
- Reglas de las demos: sin tarjetas con sombra, sin gradientes, sin emojis, mucho aire, 100% responsivas (probar a 360 y 390 px), solo datos reales (nada de precios, fotos ni reseñas inventadas).

## Copy (skills en `.claude/skills/`)
- `humanizer` para mensajes y textos de páginas; `copywriting` y `marketing-psychology` para la oferta.
- Nunca prometer clientes, ventas ni posiciones en Google.
