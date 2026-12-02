# App Horarios Cañaveral — contexto para trabajar el proyecto

## Qué es
App web para hacer los horarios del personal de las sedes de **Supertiendas Cañaveral S.A.S.** (Colombia).
Reemplaza el formato Excel "V7" de horarios. Sede piloto: **Trialto** (unas 35 personas).
La usan supervisores y administradores de tienda: gente con poco tiempo y poca experiencia con tecnología.
Debe funcionar en **celular, tablet y PC** y verse con **estilo iPhone** (iOS).

Dueño del proyecto: Felipe (Analista de Gestión Humana). Escribe en español informal.

## Archivos
| Archivo | Qué es |
|---|---|
| `src/app.src.html` | **El código fuente.** Todo el HTML, CSS y JavaScript (vanilla, sin frameworks) en un solo archivo, comentado en español. Aquí se hacen los cambios. |
| `src/turnos.json` | Catálogo de turnos de Trialto (sección, cargo, hora inicio/fin, puestos con código S1, C1… y sus funciones y cupos). |
| `src/fest2.json` | Festivos 2026–2027 del V7. Para otros años la app los calcula sola (Ley Emiliani, función `festivosColombia`). |
| `build.py` | Arma la app final: mete turnos y festivos en el HTML y mete adentro las librerías de PDF/Excel. |
| `index.html` | **La app final (un solo archivo, ~2,7 MB, funciona sin internet).** Es lo que se publica. No editar a mano: se genera con `build.py`. |
| `dist/horarios_cdn.html` | Misma app pero cargando las librerías desde CDN (más liviana, necesita internet). |
| `package.json` | Versiones fijas de las librerías: jspdf 2.5.1, jspdf-autotable 3.8.2, exceljs 4.4.0, xlsx 0.18.5. |

Compilar: `npm install && python3 build.py`

## Los pasos de la app (pestañas)
1. **Personal**: carga el maestro de personal (Excel) o se pega/agrega a mano. La cédula es la llave de todo.
2. **Dominicales**: quién trabaja (TD) o descansa (D) cada domingo; DD = descanso compensatorio entre semana.
3. **Semana**: turno principal de cada persona + cambios por día. Códigos de puesto S1, C1… (cupos por puesto).
4. **Revisar** ("Lo que pasó de verdad"): horario REAL (novedades, cambios de hora, marcaciones del lector facial).
5. **Enviar**: PDF por persona, PDF de la semana, texto WhatsApp, Excel del mes, copia de seguridad.
6. **Extras**: recargos y horas extras por quincena, OK por persona, PDF para firmar, archivos de nómina.
- **Analítica**: cumplimiento de lo planeado vs real, personas por hora, aperturas/cierres, horas por categoría.

## Reglas de negocio (no cambiar sin confirmar con Felipe)
- **Programado vs real**: `D().sched` = programado (Semana); `D().real` = lo que pasó (Revisar). `USAR_REAL` decide cuál lee `celda()`. Revisar/Extras usan real; Enviar usa programado.
- **Dominicales**: ocasional = hasta 2 domingos al mes, NO lleva DD; habitual = 3 o más, lleva DD en la semana de cada domingo trabajado. Supervisores y administradores deben ser ocasionales: solo un aviso "Ojo", nunca bloquea. El festivo es independiente del domingo.
- **Horas extras**: más de 9 h en el día ya es extra; más de 42 h a la semana (lunes a sábado, máx. 9 h/día, novedades con horas cuentan 7 h) también, repartidas desde el sábado hacia atrás. Máximo 2 h extra por día: solo avisa.
- **Recargos**: nocturno de 19:00 a 06:00 (Ley 2466 de 2025). TODA hora en su franja lleva recargo, sea ordinaria o extra (ej.: 3 RN + 1 HENO). Si un turno pasa la medianoche, las horas después de las 12 se pagan según el día siguiente (sábado→domingo = dominical).
- Categorías: HEDO, HENO, HEDDF, HENDF, RD, RF, RNDF, RN. Siglas de nómina: N, DD, DN, FD, FN, ED, EN, EDD, EDN, EFD, EFN.
- **Novedades que NO suman horas**: FI (falta injustificada), LN (licencia no remunerada), S (suspensión), y R, N, LM. Las que cuentan 7 h: D, I, F, V, LP, LR, P.
- **Turnos partidos**: más de 31 min entre tramos. Máximo 2 por semana: solo aviso.
- **Cupo de puesto** superado: aviso, no bloqueo.
- **Asesores de experiencia**: eligen un rol distinto cada día (multirol).
- **Archivos de nómina** (Extras): plano TXT de ancho fijo (nombre `AAAAMMDDHHMMSS.txt`) y `NOVEDADES_NMQ103.xlsx`. Solo incluyen personas con OK y con cédula; si falta alguna, la app avisa.
- **Marcaciones** (opcional): Excel "Registro de autenticación de persona" del lector facial. Marcas repetidas en menos de 3 min = una sola; pausa de hasta 31 min = break (se cuenta como trabajado: pendiente de confirmar); tolerancia de 5 min para llegó tarde/salió antes; días con marcas impares quedan "Por resolver" y el supervisor pone la hora. Une turnos de noche (entrada desde las 6 p. m., salida antes de las 12 m. del día siguiente). Una corrección hecha a mano en Revisar nunca se pisa al volver a subir el archivo.

## Guardado de datos
- Siempre en `localStorage` del navegador (clave `horarios-canaveral-v1`).
- **Nube (solo cuando la app corre como artifact de claude.ai)**: usa `window.claude.use('db')` y `use('user')` para guardar en la base privada de cada usuario (`data/users/<id>/…`), partida en pedazos de 100.000 caracteres, con detección de conflictos entre equipos y una **copia automática por día** (últimos 7 días, restaurables en Enviar → Más opciones).
- **Fuera de claude.ai (por ejemplo GitHub Pages) `window.claude` no existe**: la app lo detecta y sigue funcionando solo con el navegador; en ese caso muestra el aviso diario "Descargar copia de hoy" (.json) y la copia se carga desde la bienvenida o desde Enviar. No hay que quitar ese código: ya está preparado para las dos situaciones.

## Ayuda para el usuario
- Bienvenida corta solo la primera vez en cada equipo (recorrido de 5 tarjetas, se puede saltar).
- Botón **?**: lo que le falta del mes (con botón "Ir"), qué se hace y cuándo, guía de cada paso.
- En cada pantalla: enlace **¿Cómo se hace?** (guía rápida). Botón **Aa**: glosario de siglas.
- Todas las ventanas tienen X para cerrar.

## Cómo trabaja Felipe (respetar siempre)
- Ir **por partes**, un cambio a la vez.
- **Cambios quirúrgicos**: no refactorizar ni reorganizar lo que no se pidió.
- Código **bien hecho y comentado en español**, para que otra persona lo entienda.
- Entregar archivos completos, no fragmentos.
- La gente que usa la app no sabe de tecnología: textos cortos, claros y en español sencillo.
- Probar en celular (iPhone), tablet y PC; modo claro y oscuro; botones de al menos 44 px.

## Ojo con los datos personales
La app guarda nombres y cédulas **solo en el navegador / nube privada del usuario**; el `index.html` no trae datos de personas.
**Nunca subir al repositorio** copias `.json`, archivos de marcaciones, maestros de personal ni archivos de nómina.
Agregar al `.gitignore`: `*.json` dentro de carpetas de datos, `*.xlsx`, `*.txt` de nómina, `node_modules/`.

## Pendientes por confirmar con la jefe
- ¿El break de 15 min se cuenta como tiempo trabajado?
- Tolerancia de 5 min para llegadas tarde / salidas antes.
- Rangos de color del cumplimiento (95 % y 85 %).
- NMQ103: ¿decimal con coma o punto? y la columna SUCURSAL.
- ¿Los asesores pueden cubrir Proteínas? ¿Otros cargos multirol?
- Permiso (P): ¿pagado? ¿novedad PNR?
- Archivo de marcaciones de Trialto para probar (se probó con el de Paso Ancho).
