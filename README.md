# FutbolMania

Web de un solo archivo con los partidos de fútbol de todo el mundo por día (con las horas en la zona horaria de tu navegador), equipos, ligas, jugadores, goleadores, trofeos y análisis de partidos. Incluye un gráfico de partidos por hora, filtros por estado (en directo, próximos, finalizados), por zona y por equipo o competición, y se actualiza sola mientras hay partidos en juego.

**Web publicada:** https://ialcaniz.github.io/futbol-mundial/

## Datos

Los partidos salen de la API pública de ESPN (`site.web.api.espn.com`), que no necesita clave y permite peticiones desde el navegador. No hay servidor propio: todo se ejecuta en el navegador.

## Limitaciones

- Solo aparecen las ligas y competiciones que cubre ESPN.
- Si ESPN cambia o bloquea su API, la web deja de mostrar partidos.
- En algunos navegadores o redes (por ejemplo Brave) el servidor de respaldo de ESPN puede devolver 403; la web prueba primero el principal.
- Los visores que bloquean conexiones externas (vistas previas, artifacts) no cargan datos: hay que abrirla en un navegador normal.
