# Fútbol mundial

Web de un solo archivo (`futbol-mundial.html`, en GitHub Pages como `index.html`) que muestra los partidos de fútbol de todo el mundo por día, con horas en la zona horaria local del navegador. HTML + CSS + JS sin dependencias, salvo Google Fonts.

## Funciones
- Selector de día (ayer, hoy, próximos 7 días y calendario).
- Gráfico de 24 barras con el número de partidos por hora; un clic en una barra filtra esa hora.
- Filtros por estado (todos / en directo / próximos / finalizados), por zona (Europa, América, Asia y Oceanía, África, Mundial, Otras) y buscador de equipo o competición.
- Filtro de competición: campo de texto con sugerencias (`<datalist>`, `drawLeagueSel`) de las competiciones del día en la zona elegida, con zona y nº de partidos. Texto parcial = todas las que lo contienen («premier», «spanish»); nombre exacto = solo esa (`lgOk`). Sin acentos, se guarda en `fm-prefs` y se mantiene al cambiar de día (aviso si ese día no juega ninguna). Al cambiar a una zona donde no hay ninguna que encaje, se vacía.
- Botón «✕ Quitar filtros (n)»: solo visible con algún filtro activo (estado, zona, competición, búsqueda u hora); los quita todos y mantiene el día y la agrupación.
- Agrupación por competición o por hora. Muestra marcador, minuto en directo, estadio y TV.
- Autorrefresco cada 60 s si hay partidos en juego (cada 5 min si es hoy y no hay ninguno).
- Pestañas **Partidos** / **Equipos** / **Ligas** / **Jugadores** (`setView` y el objeto `VIEWS` muestran u ocultan los bloques de cada una).
- Jugadores: se elige una liga nacional, «Todas las ligas» o «Todas las ligas · zona», y se cargan las plantillas de todos sus equipos (una consulta `roster` por equipo, 8 a la vez; en «Todas» liga a liga, mostrando lo ya cargado: ~800 equipos, ~26.000 jugadores). Caché 12 h en `fm-pl2:<slug>` en formato compacto (`packPl`/`unpackPl`; todas las ligas ocupan ~2,4 M caracteres). Filtro por equipo (`pteam`, se rellena con los de la selección), buscador de jugador, equipo o país, filtro por posición y orden por goles, asistencias, G+A, partidos, amarillas, edad o nombre (columna resaltada). Muestra 150 y «Mostrar más». Enter con un único resultado abre la ficha.
- Ligas: todas las competiciones de `LEAGUES` (ligas, copas y torneos) agrupadas por zona u ordenadas por nombre o nº de equipos; filtros por zona y tipo, y buscador de liga o equipo. Al tocar una se despliega su clasificación (PJ, G, E, P, GF, GC, DG, Pts, colores y leyenda de `note`); tocar un equipo abre su ficha y «Ver partidos de esta competición» el de la competición (ver Calendario). En Partidos, si el texto buscado es el nombre exacto de una competición, solo filtra esa.
- Vista `cal` (sin pestaña propia; «← Volver» regresa a la pestaña y posición de origen, también tras saltar de ficha en ficha):
  - **Ficha de equipo** (`renderTeamPage`): cabecera (escudo, posición en su liga, zona de la tabla, entrenador, competiciones, enlace a ESPN), casillas de Pts/PJ/G/E/P/GF/GC/DG, próximo partido, racha de los últimos 5 (V/E/D, todas las competiciones), último resultado, clasificación alrededor del equipo (con «Ver clasificación completa» → Ligas desplegada), goleadores y asistentes, partidos (Próximos/Resultados) y plantilla por posición (dorsal, bandera, edad, PJ, G, A, TA, TR).
  - **Ficha de jugador** (`renderPlayerPage`): foto (`playerPhoto`: la de ESPN si existe; si no, la miniatura de su artículo en la Wikipedia inglesa con enlace «Foto: Wikipedia»; si no hay, el escudo) con el escudo del equipo como insignia, bandera, dorsal, posición, equipo (enlace a su ficha), edad y fecha de nacimiento, nacionalidad, altura (cm) y peso (kg); totales de la temporada actual en todas las competiciones (solo suma los splits de esa temporada, p. ej. «2026-27 …», sacada de `statsSummary`; el Mundial, amistosos y torneos de verano del año anterior salen atenuados en la tabla y no cuentan; si la temporada aún no tiene datos, la más reciente) (titular, goles, asistencias, tiros, faltas, fueras de juego, tarjetas), tabla por competición (incluida su selección), partido a partido de todas las competiciones de la temporada (rival, competición, resultado desde su punto de vista, G, A, tiros, TA; `seasonSplits()` decide la temporada) y noticias de ESPN. Se abre desde la plantilla y los goleadores de la ficha de equipo y desde la pestaña Jugadores.
  - Historial (`hist`): «← Volver» regresa a la ficha anterior (jugador → equipo) en la misma posición y, al final, a la pestaña de origen.
  - **Calendario de competición**: mes a mes con flechas, agrupado por día y saltando a hoy.
- Buscadores sin acentos ni mayúsculas (`norm`). En Equipos, Enter con un único resultado abre su ficha. Los equipos masculino y femenino de un club se llaman igual (p. ej. Sevilla en LALIGA y en Liga F): los distingue la liga.
- Equipos lista los de cada liga nacional (`TLEAGUES`: slugs `xxx.N`, `xxx.w.1`, `usa.nwsl`; sin copas ni torneos internacionales) con posición, puntos y PJ; filtros por zona, liga y buscador; orden por nombre A–Z / Z–A, liga (con su clasificación), zona o puntos. Tocar un equipo abre su ficha.
- Guarda pestaña, agrupación, zona y orden de equipos en localStorage (`fm-prefs`), los nombres de liga en caché (`fm-leagues`) y las clasificaciones 12 h (`fm-std2`, ~250 KB, con el id de cada equipo; `loadStd()` las descarga una vez para Equipos y Ligas).

## Datos: API pública de ESPN (sin clave, con CORS)
- Servidor principal: `https://site.web.api.espn.com/apis/site/v2/sports/soccer/`. Respaldo: `https://site.api.espn.com/...`, que en Brave y en algunas redes devuelve 403 "Access Denied". La función `api()` prueba uno y luego el otro.
- `all/scoreboard?dates=YYYYMMDD&limit=1000` es el listado global. `{slug}/scoreboard?dates=YYYYMMDD` devuelve una liga (esp.1, eng.1, uefa.champions…).
- La API no admite rangos de fechas (`dates=A-B` da 400). Por eso se piden D-1, D y D+1 por separado y se filtra por la fecha local.
- El listado global no trae el nombre de la liga, solo su id dentro de `event.uid` (`l:740`). Los nombres salen de `leagues[0]` en las consultas por liga. Para los ids desconocidos se llama a `all/summary?event={id}` y se lee `header.league` (name, slug).
- Equipos: `{slug}/teams` NO admite CORS (falla en el navegador). Se usa la clasificación `https://site.web.api.espn.com/apis/v2/sports/soccer/{slug}/standings` (ruta `/apis/v2`, no `/apis/site/v2`): `children[].standings.entries[]` con `team` (displayName, logos) y `stats` (rank, points, gamesPlayed). Varias `children` = conferencias o grupos (MLS, Argentina…). Ligas fuera de temporada (p. ej. irl.1, egy.1, kor.1) pueden no devolver nada; en fases finales (col.1) solo salen los clasificados.
- Calendario de equipo (sí admite CORS): `all/teams/{id}/schedule` (jugados en la temporada, todas las competiciones) y `all/teams/{id}/schedule?fixture=true` (próximos). Ahí `score` es un objeto `{value, displayValue}` y el escudo va en `team.logos[0]`; `toMatch()` normaliza ambos formatos.
- Plantilla (sí admite CORS): `{slug}/teams/{id}/roster` → `athletes[]` (displayName, jersey, age, citizenship, flag.href, position.name, statistics.splits.categories[].stats: appearances, totalGoals, goalAssists, yellowCards, redCards…) y `coach[]`. En cambio `{slug}/teams/{id}` y `all/teams/{id}` (sin /schedule o /roster) NO admiten CORS.
- Jugador (sí admiten CORS, host site.web): `/apis/common/v3/sports/soccer/athletes/{id}` (athlete: displayJersey, position, team, displayDOB, age, displayHeight en pies, displayWeight en lbs, citizenship, flag), `/overview` (statistics.names + splits por competición; news) y `/gamelog?league={slug}&season={año}` (uno por competición; sin `league` solo da la liga principal; events con opponent, atVs, homeTeamScore/awayTeamScore, gameResult W/D/L; estadísticas por partido en seasonTypes[].categories[].events[]). `e.score` no siempre está ordenado desde el jugador: se usa `myScore()`.
- Fotos: `https://a.espncdn.com/i/headshots/soccer/players/full/{id}.png` (solo existe para pocos jugadores; la API no trae `headshot`). Respaldo: API de Wikipedia con CORS (`en.wikipedia.org/w/api.php?...&origin=*&prop=pageimages|description&titles=`), probando «Nombre (footballer, born AAAA)», «Nombre (footballer)», «Nombre (soccer)» y «Nombre»; solo vale si la descripción es de futbolista y el año de nacimiento coincide. La búsqueda libre de Wikipedia daba jugadores equivocados.
- Calendario de competición: `{slug}/scoreboard?dates=YYYYMM` devuelve el mes entero (los rangos `A-B` siguen dando 400).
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
