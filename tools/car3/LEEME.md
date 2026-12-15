# LEER PRIMERO: sistema vigente desde el 14-12-2026

Billy rechazó las plantillas de texto sobre fondo oscuro (`render.py` / `render2.py`). **No usarlas más.** Todo carrusel o historia nueva va con este sistema:

1. 5 fotos realistas con Canva `generate-image` (4:5, sujeto en la mitad de abajo, mitad de arriba oscura y sin detalle, sin letras). Escena chilena, distinta en cada lámina y en cada carrusel.
2. Textos en `tools/foto/AAAA-MM-DD.json` y capas con `python3 tools/foto/capas.py <json> img/foto/AAAA-MM-DD/` (Unbounded + Anton + Inter Tight, logo USUREX con REX lima). Gancho: frase real de cliente o dato local verificado. Cortar líneas con `<br>`, sin palabras sueltas.
3. `git push`, subir las capas a Canva (`upload-asset-from-url`) y montarlas sobre las fotos. Base para copiar: diseño `DAHdzqbMOKY` (páginas 1-5 TikTok 1080x1920 con foto en y=570; 6-10 Instagram 1080x1350). Bajar la foto en las de Instagram para que ninguna cara quede bajo el texto.
4. Revisar las 10 miniaturas antes de guardar.
5. Los enlaces de exportación de Canva vencen en cerca de 1 hora: exportar y publicar a la hora (mensaje programado a las 13:22), no dejar el post programado con días de anticipación.
6. Nunca decir en público que las fotos están hechas con IA.

---

# Sistema anterior (solo referencia, en desuso)

1. `cp -r tools/car3/fonts /home/claude/fonts` (el renderer busca las fuentes en /home/claude/fonts).
2. `python3 tools/car3/render2.py <spec.json> <carpeta_salida> <prefijo>` genera `<prefijo>_ig_01..05.jpg` (1080x1350) y `<prefijo>_tt_01..05.jpg` (1080x1920) y corre `qa.py` (zonas seguras TikTok, número de portada = número de pasos, frases prohibidas). Si dice "QA FALLÓ", acortar textos y volver a renderizar.
3. Tipos de lámina: `cover` (con `chat`), `cover2` (cifra grande `fig`), `step` (con `quote`/`reply` o solo `why`+`foot`), `close`. Resaltado: `[[rosado]]`, `{{lima}}`. Campo opcional `src` para la fuente del dato.
4. Ejemplos: `tools/car3/w1/*.json` y `tools/car3/w1/cta/*.json` (cierre con CTA "Comenta REX").
5. Subir imágenes a `img/car3/<AAAA-MM-DD>/` y usar las URLs raw.githubusercontent.com en Zernio.
