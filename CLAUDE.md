# Fútbol mundial

Web de un solo archivo (`futbol-mundial.html`, en GitHub Pages como `index.html`) que muestra los partidos de fútbol de todo el mundo por día, con horas en la zona horaria local del navegador. HTML + CSS + JS sin dependencias, salvo Google Fonts.

## Funciones
- Selector de día (ayer, hoy, próximos 7 días y calendario).
- Gráfico de 24 barras con el número de partidos por hora; un clic en una barra filtra esa hora.
- Filtros por estado (todos / en directo / próximos / finalizados), por zona (Europa, América, Asia y Oceanía, África, Mundial, Otras) y buscador de equipo o competición.
- Agrupación por competición o por hora. Muestra marcador, minuto en directo, estadio y TV.
- Autorrefresco cada 60 s si hay partidos en juego (cada 5 min si es hoy y no hay ninguno).
- Guarda la agrupación y la zona en localStorage (`fm-prefs`) y los nombres de liga en caché (`fm-leagues`).

## Datos: API pública de ESPN (sin clave, con CORS)
- Servidor principal: `https://site.web.api.espn.com/apis/site/v2/sports/soccer/`. Respaldo: `https://site.api.espn.com/...`, que en Brave y en algunas redes devuelve 403 "Access Denied". La función `api()` prueba uno y luego el otro.
- `all/scoreboard?dates=YYYYMMDD&limit=1000` es el listado global. `{slug}/scoreboard?dates=YYYYMMDD` devuelve una liga (esp.1, eng.1, uefa.champions…).
- La API no admite rangos de fechas (`dates=A-B` da 400). Por eso se piden D-1, D y D+1 por separado y se filtra por la fecha local.
- El listado global no trae el nombre de la liga, solo su id dentro de `event.uid` (`l:740`). Los nombres salen de `leagues[0]` en las consultas por liga. Para los ids desconocidos se llama a `all/summary?event={id}` y se lee `header.league` (name, slug).
- La zona se deduce del prefijo del slug (esp, eng, mex, uefa, fifa…) con el objeto `ZONES`.

## Limitaciones
- Solo aparecen las ligas que cubre ESPN.
- No funciona en la vista previa de Claude ni como artifact de claude.ai, porque bloquean las conexiones externas. Hay que abrirla en el navegador o en GitHub Pages.

## Publicación (GitHub Pages)
- Web: https://ialcaniz.github.io/futbol-mundial/
- Repositorio público: https://github.com/ialcaniz/futbol-mundial (rama `main`, carpeta raíz).
- GitHub Pages sirve `index.html`. `futbol-mundial.html` es el original: tras editar uno, copia los cambios al otro (`Copy-Item futbol-mundial.html index.html`) para que no se desincronicen.
- Para actualizar: `git add -A`, `git commit -m "..."`, `git push`. El despliegue tarda 1–2 min; se puede seguir con `gh api repos/ialcaniz/futbol-mundial/pages/builds/latest --jq .status` hasta que diga `built`.
- La identidad de git está configurada solo en este repo (email noreply de GitHub); la global tiene valores de ejemplo.

## Ideas pendientes
Equipos favoritos y avisos al empezar un partido.
