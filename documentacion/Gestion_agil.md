# Gestión ágil de Viajes Aventura

**TI3021 ES4, 17 de diciembre de 2026.** Alcance técnico revisado hasta el commit 708e3f3 de la rama feature/ventas-asistidas. Referencias de evaluación G.9, G.10, G.11 e I.12.

## Objetivo y forma de trabajo

La agencia necesita confirmar una venta sin exceder el cupo, conservar la tarifa contratada y saber quién puede cancelar. El primer incremento resolvió ese recorrido. Los siguientes incorporaron las condiciones por perfil, la interfaz y la revisión del producto.

Organicé el proyecto en incrementos cortos. La agrupación de S1 a S4 se reconstruyó el 17 de diciembre a partir de commits, decisiones y pruebas. Los puntos expresan complejidad relativa estimada durante la revisión. No miden horas ni acreditan reuniones. En S5 cerré la revisión técnica local. La publicación queda sujeta a mi revisión final. No se calcula velocidad con datos retrospectivos.

## Responsabilidades

| Función | Responsable y decisión | Evidencia |
|---|---|---|
| Priorizar el producto | Elegí el alcance y resolví reglas de venta, cancelación y diseño. | Tarifa vigente al confirmar, plazas enteras y tres perfiles. |
| Organizar el trabajo | Fijé el orden de revisión, el cierre del alcance y la prioridad de la entrega escrita. | Plan inicial del 16 y revisión del 17 de diciembre. |
| Desarrollar e integrar | Trabajé en reglas_benjamin.py. Me apoyé en Codex y Claude para pruebas, integración por capas, interfaz y documentación. | 8292738, 87f32b4 y 1e52442. |
| Verificar y aceptar | Revisé criterios y pantallas. Las ejecuciones automatizadas se registran por separado de la aceptación humana. | practica.py, test_benjamin.py y registro de pruebas. |

La concentración de funciones limita la revisión independiente. Para reducir ese riesgo se fijaron resultados esperados, se contrastaron las reglas con SQLite y se conservaron pruebas repetibles. La IA fue una herramienta de apoyo. La aprobación de la versión me corresponde.

## Product Backlog

El orden responde al riesgo de perder ventas, alterar el historial o exponer datos. **M** identifica una necesidad imprescindible y **A** una mejora de prioridad alta. **1 punto** corresponde a una tarea acotada, **2** a una regla con pruebas, **3** a varias capas y **5** a una integración con riesgo de concurrencia o seguridad. Los puntos son estimaciones relativas, no puntos de la rúbrica. El estado «probado» se refiere a los escenarios registrados.

| Orden | Historia y requisito | Prioridad | Pts. | Criterio de aceptación | Estado |
|---|---|---|---|---|---|
| HU01 | Como usuario quiero iniciar sesión para que otra persona no opere con mi cuenta. RF01–04, RNF01–02 | M | 5 | Rechazar credenciales inválidas y operaciones de otro rol. | Probado |
| HU02 | Como administrador quiero mantener los destinos para publicar información y tarifas vigentes. RF05–08 | M | 3 | Dar de baja sin romper una ruta existente. | Probado |
| HU03 | Como administrador quiero ordenar varios destinos para calcular el valor de cada viaje. RF09–11 | M | 3 | Exigir al menos dos destinos activos y sumar sus tarifas. | Probado |
| HU04 | Como cliente quiero consultar fechas y cupos para elegir una salida disponible. RF14, RNF05 | M | 2 | Filtrar por viaje o destino y reconocer salidas agotadas. | Probado |
| HU05 | Como cliente quiero confirmar todas las plazas juntas para evitar que parte de mi grupo quede fuera. RF15, RNF03 | M | 5 | Dos solicitudes por la última plaza producen una venta. | Probado |
| HU06 | Como cliente quiero recuperar mi reserva para comprobar el recorrido y el valor que acepté. RF16, RNF04 | M | 3 | Reabrir y conservar tarifa, detalle y titular. | Probado |
| HU07 | Como administrador quiero ajustar la capacidad para ofrecer las plazas disponibles sin afectar las ya vendidas. RF12–13 | M | 3 | Conservar condiciones con historial, respetar lo vendido y rechazar cambios desde fichas antiguas. | Probado |
| HU08 | Como titular quiero restringir el acceso a los archivos para proteger mis datos en un equipo compartido. RNF08 | M | 3 | Rechazar una copia con permisos adicionales. Verificar también el equipo de destino. | Parcial |
| HU09 | Como cliente quiero conocer el plazo para cancelar a tiempo y liberar mis plazas. RF17 | A | 2 | Devolver cupos una vez antes del día de salida. | Probado |
| HU10 | Como administrador quiero explicar el motivo de una cancelación para que el cliente sepa qué pasó con su viaje. RF19 | A | 3 | Exigir motivo y autor, y mantener el límite del día de salida. | Probado |
| HU11 | Como administrador quiero consultar la ocupación para saber cuántas plazas siguen comprometidas. RF18 | A | 2 | Excluir bajas de los totales y comprobar el filtro de la tabla. | Probado |
| HU12 | Como cliente quiero revisar el total antes de confirmar para detectar cambios de precio. RNF06 | M | 3 | Mostrar total y bloquear cantidades inválidas. Revisar escala en destino. | Parcial |
| HU13 | Como responsable técnico quiero relacionar cada regla con su prueba para repetirla después de un cambio. RNF07 | M | 3 | Relacionar 30 requisitos con modelos y evidencia ejecutable. | Documentado |
| HU14 | Como evaluador quiero iniciar una demostración limpia para comprobar el proyecto sin depender del computador del estudiante. G.9–11, I.12 | M | 3 | Extraer el paquete final, abrir el informe y ejecutar la demo limpia. | Probado en local |
| HU15 | Como agente quiero registrar una reserva a nombre del cliente sin pedir su contraseña. RF20–22 | M | 5 | Crear o elegir ficha, vender y consultar solo ventas propias. | Probado |

HU01 habilita las operaciones privadas. HU02 y HU03 alimentan HU04. HU05 exige sesión y una oferta vigente. HU06 conserva la evidencia necesaria para revisar HU07 y HU09–11. HU08 y HU12 se aplican a varias historias. El orden dentro de cada grupo se ajustó a sus dependencias.

## Plan en dos sprints según la clase 15

Para ordenar las decisiones distinguí cuatro responsabilidades. En diseño pedí comparar alternativas a partir de mi Segundo Cerebro. En seguridad y pruebas me apoyé en Codex y Claude. Los ciclos S1 a S5 documentan avances previos. Para contrastar con la clase agrupé las historias por objetivo sin inventar fechas de sesión ni revisiones docentes. Las fechas corresponden a mis registros de trabajo.

| Sprint | Responsable | Fechas de referencia | Historias | Puntos |
|---|---|---|---|---:|
| 1 · Datos y acceso | Benjamín Olivares | 16 dic. · referencia C16 | HU01, HU02, HU03 y HU08 | 14 |
| 2 · Operación y cierre | Benjamín Olivares | 16 y 17 dic. · trabajo previo a C17 | HU04–07, HU09–15 | 34 |

Había fijado el jueves al mediodía como límite para agregar funciones. Después de revisar la clase 15 hice una excepción para HU15. Pedí que la venta asistida se desarrollara en una rama independiente para conservar la versión anterior. Los commits 290c0c1, b0da25b y 360a124 separan la ficha y la cuenta, incorporan al agente y prueban los permisos. En 7ca97ea y d7378a3 añadí con Codex la preparación de la demo y la interfaz. La copia extraída pasó las 83 pruebas.

## Sprint Backlog · registro de avances

Las fechas son locales de Chile. Los commits señalan hitos observados, sin atribuir toda la actividad entre dos marcas a tiempo trabajado. Asumí las tareas con asistencia de IA según las responsabilidades anteriores. Cada historia se cuenta una sola vez en el incremento de referencia, aunque tenga correcciones posteriores.

| Ciclo | Objetivo y alcance | Tareas verificables | Pts. | Revisión y evidencia |
|---|---|---|---|---|
| S1. 16 dic. | Venta base. HU02, HU03, HU05 | Construir tablas y relaciones, calcular el precio, validar cupos y ensayar dos clientes. | 11 | 0573207 a 6071da7. Valle del Elqui y última plaza concurrente. |
| S2. 16 dic. | Reglas por perfil. HU01, HU06, HU09, HU10 | Integrar contraseña y permisos, separar servicios, registrar al autor de la baja y reabrir la base. | 13 | 87f32b4 a 70719f4. Se verificaron fechas límite, bloqueo y migración. |
| S3. 16–17 dic. | Uso en escritorio. HU04, HU11, HU12 | Comparar propuestas, incorporar modos claro y oscuro, mostrar totales, revisar historial y formularios. | 7 | 954b460 a a7d4f05. El total desfasado motivó una prueba de regresión. |
| S4. 17 dic. | Integridad y documentación. HU07, HU08, HU13 | Reproducir la edición obsoleta, restringir cambios, revisar permisos y enlazar los modelos. | 9 | 44f2353 a f4aa1d8. 68 pruebas aprobadas. Permisos del equipo final aún por comprobar. |
| S5. 17 dic. | Entrega revisable. HU14 | Consolidar planificación e informe, validar autoría, cotejar rúbrica y extraer el paquete final. | 3 | Cierre local con apoyo de Codex. En f1fa6a7 y 2b545c5 corregí con asistencia de IA los casos de HU01, HU02, HU05 y HU06. La copia extraída pasó 74 pruebas. Entrega en plataforma pendiente. |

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
| 18 dic. | Fecha de entrega comunicada | En el Ambiente de Aprendizaje me piden el enlace de Git. La primera carga queda en borrador hasta que pulse «Enviar Tarea». |

**Criterio de terminado.** Una historia se da por comprobada cuando pasa su escenario de aceptación y queda una referencia recuperable. La entrega completa requiere además coherencia entre el código y el informe, una demo que abra desde la copia extraída, revisión de los límites declarados y ausencia de bases personales o claves reales.

**Retrospectiva.** Probar con dos clientes permitió detectar conflictos que una venta aislada no revela. El formulario de edición ofrecía cambios que SQLite rechazaba cuando ya había historial. La corrección trasladó esa restricción a la pantalla y al repositorio. Para el próximo incremento conviene registrar la decisión, la prueba y su resultado al cerrar cada historia. Hacerlo después impide conocer con precisión el esfuerzo efectivo.

**Trabajo aplazado.** Se mantienen fuera de esta entrega el cierre por inactividad y las ilustraciones adicionales. En S5 incorporé con apoyo de Codex el plazo de cancelación, el número de reserva, los subtotales y la explicación del historial. Para HU07 usé M porque RF12 limita la capacidad. RF13 mantiene su prioridad A aunque comparta historia. El orden de los requisitos facilita la lectura. Para programar seguí las dependencias.

[Requerimientos](Requerimientos.md) · [Matriz de trazabilidad](Matriz.md) · [Registro de pruebas](evidencias/pruebas.txt)

## Cierre de HU07

Usé S1 a S5 para identificar avances del trabajo original. Al reorganizarlos en dos sprints dejé 14 puntos en el primero y 34 en el segundo. El segundo reúne la integración de las reservas, la cancelación y las pruebas de ambos canales. Solo HU15 aporta cinco puntos. Esta distribución describe el trabajo que hice y no permite estimar horas ni velocidad para otro proyecto.

Volví a abrir HU07 porque una ficha antigua permitía editar o retirar un paquete distinto y sobrescribir un ajuste de capacidad. En 708e3f3 cerré esos casos con la revisión del paquete. Codex ejecutó las 88 pruebas desde una copia extraída. En HU08 y HU12 mantengo pendiente la comprobación en el equipo de evaluación.
