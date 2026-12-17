# Gestión ágil de Viajes Aventura

**TI3021 ES4, 17 de diciembre de 2026.** Alcance técnico revisado hasta el commit f4aa1d8 de la rama desarrollo. Referencias de evaluación G.9, G.10, G.11 e I.12.

## Objetivo y forma de trabajo

La agencia necesita confirmar una venta sin exceder el cupo, conservar la tarifa contratada y saber quién puede cancelar. El primer incremento resolvió ese recorrido. Los siguientes incorporaron las condiciones por perfil, la interfaz y la revisión del producto.

El desarrollo fue individual y se organizó en incrementos cortos. La agrupación de S1 a S4 se reconstruyó el 17 de diciembre a partir de commits, decisiones y pruebas. Los puntos expresan complejidad relativa estimada durante la revisión. No miden horas ni acreditan reuniones. S5 es el plan de cierre vigente. No se calcula velocidad con datos retrospectivos.

## Responsabilidades

| Función | Responsable y decisión | Evidencia |
|---|---|---|
| Priorizar el producto | Benjamín Olivares eligió el alcance y resolvió reglas de venta, cancelación y diseño. | Tarifa vigente al confirmar, plazas enteras y dos perfiles. |
| Organizar el trabajo | Benjamín fijó el orden de revisión, el cierre del alcance y la prioridad de la entrega escrita. | Plan inicial del 16 y revisión del 17 de diciembre. |
| Desarrollar e integrar | Benjamín implementó reglas en reglas_benjamin.py. Usó asistencia de IA para pruebas, integración por capas, interfaz y documentación. | 8292738, 87f32b4 y 1e52442. |
| Verificar y aceptar | Benjamín revisa criterios y pantallas. Las ejecuciones automatizadas se registran por separado de la aceptación humana. | practica.py, test_benjamin.py y registro de pruebas. |

La concentración de funciones limita la revisión independiente. Para reducir ese riesgo se fijaron resultados esperados, se contrastaron las reglas con SQLite y se conservaron pruebas repetibles. La IA fue una herramienta de apoyo. La responsabilidad de aprobar la versión corresponde al estudiante.

## Product Backlog

El orden responde al riesgo de perder ventas, alterar el historial o exponer datos. **M** identifica una necesidad imprescindible y **A** una mejora de prioridad alta. **1 punto** corresponde a una tarea acotada, **2** a una regla con pruebas, **3** a varias capas y **5** a una integración con riesgo de concurrencia o seguridad. Los puntos son estimaciones relativas, no puntos de la rúbrica. El estado «probado» se refiere a los escenarios registrados.

| Orden | Historia y requisito | Prioridad | Pts. | Criterio de aceptación | Estado |
|---|---|---|---|---|---|
| HU01 | Como usuario quiero una cuenta privada. RF01–04, RNF01–02 | M | 5 | Rechazar credenciales inválidas y operaciones de otro rol. | Probado |
| HU02 | Como agente quiero administrar destinos. RF05–08 | M | 3 | Dar de baja sin romper una ruta existente. | Probado |
| HU03 | Como agente quiero publicar viajes con varios tramos. RF09–11 | M | 3 | Exigir dos destinos activos y sumar sus tarifas. | Probado |
| HU04 | Como cliente quiero ver salidas y cupos. RF14, RNF05 | M | 2 | Filtrar por viaje o destino y reconocer salidas agotadas. | Probado |
| HU05 | Como cliente quiero confirmar todas las plazas solicitadas. RF15, RNF03 | M | 5 | Dos solicitudes por la última plaza producen una venta. | Probado |
| HU06 | Como cliente quiero recuperar mi reserva. RF16, RNF04 | M | 3 | Reabrir y conservar tarifa, detalle y titular. | Probado |
| HU07 | Como agente quiero ajustar cupos sin cambiar lo vendido. RF12–13 | M | 3 | Bloquear cambios de condiciones con historial y conservar el mínimo vendido. | Probado |
| HU08 | Como titular quiero proteger mis datos locales. RNF08 | M | 3 | Rechazar una copia con permisos adicionales. Verificar también el equipo de destino. | Parcial |
| HU09 | Como cliente quiero cancelar a tiempo. RF17 | A | 2 | Devolver cupos una vez antes del día de salida. | Probado |
| HU10 | Como agente quiero cancelar una reserva con motivo. RF19 | A | 3 | Exigir motivo y autor, y mantener el límite del día de salida. | Probado |
| HU11 | Como agente quiero revisar la ocupación. RF18 | A | 2 | Excluir bajas de los totales y comprobar el filtro de la tabla. | Parcial |
| HU12 | Como usuario quiero revisar los importes antes de confirmar. RNF06 | M | 3 | Mostrar total y bloquear cantidades inválidas. Revisar escala en destino. | Parcial |
| HU13 | Como responsable técnico quiero rastrear cada regla y repetir las pruebas. RNF07 | M | 3 | Relacionar 27 requisitos con modelos y evidencia ejecutable. | Documentado |
| HU14 | Como evaluador quiero reproducir la solución desde la entrega. G.9–11, I.12 | M | 3 | Extraer el paquete final, abrir el informe y ejecutar la demo limpia. | En curso |

HU01 habilita las operaciones privadas. HU02 y HU03 alimentan HU04. HU05 exige sesión y una oferta vigente. HU06 conserva la evidencia necesaria para revisar HU07 y HU09–11. HU08 y HU12 se aplican a varias historias. El orden dentro de cada grupo se ajustó a sus dependencias.

## Sprint Backlog

Las fechas son locales de Chile. Los commits señalan hitos observados, sin atribuir toda la actividad entre dos marcas a tiempo trabajado. Las tareas se asignan a Benjamín con asistencia de IA según las responsabilidades anteriores. Cada historia se cuenta una sola vez en el incremento de referencia, aunque tenga correcciones posteriores.

| Ciclo | Objetivo y alcance | Tareas verificables | Pts. | Revisión y evidencia |
|---|---|---|---|---|
| S1. 16 dic. | Venta base. HU02, HU03, HU05 | Construir tablas y relaciones, calcular el precio, validar cupos y ensayar dos clientes. | 11 | 0573207 a 6071da7. Valle del Elqui y última plaza concurrente. |
| S2. 16 dic. | Reglas por perfil. HU01, HU06, HU09, HU10 | Integrar contraseña y permisos, separar servicios, registrar al autor de la baja y reabrir la base. | 13 | 87f32b4 a 70719f4. Se verificaron fechas límite, bloqueo y migración. |
| S3. 16–17 dic. | Uso en escritorio. HU04, HU11, HU12 | Comparar propuestas, incorporar modos claro y oscuro, mostrar totales, revisar historial y formularios. | 7 | 954b460 a a7d4f05. El total desfasado motivó una prueba de regresión. |
| S4. 17 dic. | Integridad y documentación. HU07, HU08, HU13 | Reproducir la edición obsoleta, restringir cambios, revisar permisos y enlazar los modelos. | 9 | 44f2353 a f4aa1d8. 68 pruebas aprobadas. Permisos del equipo final aún por comprobar. |
| S5. 17 dic. | Entrega revisable. HU14 | Consolidar planificación e informe, validar autoría, cotejar rúbrica y extraer el paquete final. | 3 | En curso. El archivo técnico previo no acredita la entrega académica. |

## Tiempo, revisión y entrega

| Hito local | Naturaleza | Resultado o condición de cierre |
|---|---|---|
| 16 dic., 01:49 | Evidencia de Git | 6071da7 contiene la primera interfaz de escritorio. |
| 16 dic., 17:43 | Evidencia de Git | 70719f4 vincula la prueba del historial a la matriz. |
| 17 dic., 00:02 | Evidencia de Git | a7d4f05 incluye la prueba de desglose y edición. |
| 17 dic., 12:00 | Objetivo inicial | Cerrar funciones nuevas. La revisión posterior se centró en defectos y seguridad. |
| 17 dic., 15:23 | Evidencia de Git | f4aa1d8 incorpora cinco diagramas y sus fuentes. |
| 17 dic., 19:00 | Meta interna de S5 | Revisar el informe, las observaciones de autoría y la planificación. |
| 17 dic., 22:00 | Meta interna de S5 | Validar el paquete con el informe, el código, la documentación y el registro de pruebas. |
| 18 dic. | Fecha de entrega comunicada | Confirmar en AAI el cierre efectivo, los formatos y la cantidad de archivos. |

**Criterio de terminado.** Una historia se da por comprobada cuando pasa su escenario de aceptación y queda una referencia recuperable. La entrega completa requiere además coherencia entre el código y el informe, una demo que abra desde la copia extraída, revisión de los límites declarados y ausencia de bases personales o claves reales.

**Retrospectiva.** Probar con dos clientes permitió detectar conflictos que una venta aislada no revela. El formulario de edición ofrecía cambios que SQLite rechazaba cuando ya había historial. La corrección trasladó esa restricción a la pantalla y al repositorio. Para el próximo incremento conviene registrar la decisión, la prueba y su resultado al cerrar cada historia. Hacerlo después impide conocer con precisión el esfuerzo efectivo.

**Trabajo aplazado.** Se mantienen fuera de esta entrega el cierre por inactividad y las ilustraciones adicionales. La revisión de capturas también propone aclarar el plazo de cancelación, distinguir reservas repetidas, detallar subtotales y explicar la protección de los viajes vendidos. Estas observaciones visuales quedan separadas de las comprobaciones funcionales.

[Requerimientos](Requerimientos.md) · [Matriz de trazabilidad](Matriz.md) · [Registro de pruebas](evidencias/pruebas.txt)
