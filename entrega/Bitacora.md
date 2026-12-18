# Bitácora de decisiones con IA · I.16 e I.20
Viajes Aventura · 16 y 17 de diciembre de 2026 · Benjamín Olivares Mella

## Cómo fui tomando las decisiones

Al principio le pedí a Codex que me diera opciones para poder dirigir el proyecto. En algunas cosas me quedé con lo que me propuso. En otras, al pensar qué pasaría con una reserva real, terminé cambiando parte de la propuesta. También hubo decisiones que tomé antes de ver el código y que después pudimos comprobar con las pruebas.

### Qué tenía que pasar si Luis pedía tres plazas y quedaban dos

Cuando me tocó escribir un requerimiento propio, elegí el problema de la sobreventa. Podíamos pensar que, si quedaban dos plazas, igual convenía ofrecérselas a Luis. Pero él estaba pidiendo tres. Decidí que el sistema tenía que rechazar la solicitud completa, decirle cuántas quedaban y dejar que él decidiera si le servía reservar dos.

En mi primera tarea anoté que el mensaje debía ser «Solo quedan 2 plazas disponibles». También pedí que el historial de Luis siguiera vacío y que quedaran las mismas dos plazas. Eso último me interesaba porque el mensaje podía estar bien escrito y la reserva igual podía haberse guardado.

Hice la cuenta antes de revisar el programa. En Valle del Elqui me dieron 2, 2, 0, 3 y 3 plazas libres. Después comparamos mi predicción con el resultado de `test_01_elqui`. Ese ejemplo quedó en RF15 y me sirvió también para revisar la doble cancelación.

### Qué cambiaría si la agencia subiera el precio mañana

Para mí había dos preguntas distintas. ¿Qué le muestro al cliente que ya reservó? ¿Cuánto le cobro al siguiente si el paquete ya estaba publicado?

Decidí mantener los $50.000 por persona de la primera reserva y aplicar los $60.000 a una venta nueva si esa era la tarifa vigente. Si volvía a calcular todo desde la tabla de destinos, al primer cliente le iban a aparecer $10.000 de más por persona en el historial. Por eso pedí guardar el precio de cada destino al confirmar.

Después apareció un caso que no había considerado. En la segunda auditoría, Codex cambió la fecha y el recorrido de un viaje sin cambiar el total. La reserva se confirmó igual. Ahí quedó claro que con revisar el monto no alcanzaba. Le pedí corregirlo y ahora, si cambia alguna de esas condiciones, el cliente tiene que volver a revisar el viaje.

### Qué puede cambiar la agencia después de vender

Me parecía demasiado restrictivo dejar fija la capacidad después de la primera venta. Si ya vendí tres plazas y puedo ofrecer más, me sirve poder aumentar el cupo. También puedo bajarlo a tres. Lo que no puedo hacer es dejarlo en dos porque ya tengo tres comprometidas. Ese límite quedó en `test_capacidad`.

Con el recorrido me pasó algo distinto. En mi revisión de la pantalla dije que había que explicar que no se podía editar porque ya había plazas vendidas. Al contrastar mi respuesta con la prueba de historial, vi que esa explicación quedaba corta. Si todos cancelan, vuelvo a tener las cinco plazas disponibles y todavía necesito saber qué viaje había reservado cada persona. Por eso mantuve el nombre, las fechas y la ruta aunque todas las reservas estén canceladas.

También decidí que retirar un destino de la oferta y cancelar un viaje fueran acciones separadas. Si la agencia todavía puede realizarlo, el cliente mantiene su reserva. Si ya no puede, la agencia tiene que cancelarla y explicar el motivo. Dejé el importe a devolver como registro porque en este proyecto no procesamos pagos reales.

### Por qué me importaba dónde se revisaban los permisos

En mi primera tarea me preguntaron qué pasaría si Luis intentaba ver el historial de Ana. Yo podía ocultarle el botón, pero otra pantalla igual podía llamar a la función con el identificador equivocado. Por eso pedí que el servicio obtuviera el titular desde la sesión iniciada. En `test_sistema.Sistema.test_permisos` se comprueba que Luis no pueda cancelar la reserva de Ana, ni siquiera si escribe un motivo como si fuera la agencia.

Esa decisión también influyó en la arquitectura que elegí. Dejé la interfaz para pedir y mostrar datos, los servicios para comprobar quién puede hacer cada operación y los repositorios para trabajar con SQLite. Así pudimos probar los permisos sin depender de que hubiera un botón en pantalla.

### Por qué pedí volver a diseñar el catálogo

Cuando vi la primera interfaz le dije a Codex que no me gustaba y le pedí que analizara el catálogo y la administración antes de seguir programando. Yo ya había desarrollado mi Segundo Cerebro. Ahí reúno referencias de dirección creativa y criterios que me sirven para revisar propuestas. Pedí que se retomara ese material porque quería usar en Viajes Aventura la misma forma de trabajar que ya venía desarrollando.

En el registro de 75 patrones creativos de IA hay varios que me sirvieron para comparar las propuestas. Por ejemplo, al revisar P06 y P27 vimos que la primera versión de Cuaderno nocturno repetía los paisajes de Postales en tonos más oscuros. Si reducía las dos pantallas se parecían demasiado. En la revisión quedó un solo paisaje con líneas de relieve que cambia al seleccionar el viaje. En administración también se distinguieron dos alternativas que usaban barras parecidas. La agenda pasó a mostrar los días de cada viaje sobre el mismo calendario.

Guardé las propuestas con los mismos ejemplos para comparar dónde tenía que mirar. En el catálogo quería tener el precio cerca de la acción de reservar. En administración, saber que había tres plazas ocupadas me decía poco si no sabía de cuántas. En el panel puedo leer tres de cinco y ver qué fechas ocupa la salida. Usé estas comparaciones para decidir el diseño. No hice un estudio con usuarios.

### Lo que le pedí cambiar a la propuesta que más me gustaba

Me gustó Cuaderno nocturno y quise rescatar el calendario de Agenda de viajes. Mientras explicaba lo del color primero pensé en detectar la zona horaria. Después me corregí. Lo que quería era que la aplicación cambiara según la hora a la que la persona la estuviera mirando. En cuaderno.py quedó el cambio a las 07:00 y las 19:00. Puedo revisar esos límites en test_hora_local.

También propuse que la A de Viajes y la primera A de Aventura fueran una sola en el logotipo y que pudiera usarla aparte. Pedí el concepto y los modelos en un archivo para poder intervenirlos. Trabajé sobre la identidad y devolví Viajes-Aventura-Identidad-v2.rar. Codex integró la propuesta en la aplicación. La pantalla de acceso del informe muestra el resultado.

Con los botones mandé una captura de Destinos. Nuevo destino, Editar y Retirar aparecían como rectángulos verdes muy parecidos. Quise revisar cómo se veían esas acciones en una pantalla antes de extender el cambio a todas. Para el acceso y los formularios elegí la opción A. En Mis reservas pedí conservar un detalle de la B. También pedí una revisión del diseño a otro modelo.

### Lo que encontré al leer una reserva como cliente

Al revisar Valle del Elqui escribí que la reserva cancelada parecía un duplicado de la vigente. Coincidían las fechas y en la cancelada faltaba el número. También anoté que faltaban el último día para cancelar y el desglose por persona y por destino. Para mí tenía que ser posible llegar a los $150.000 mirando el detalle, sin tener que volver al catálogo a buscar cada tarifa. Codex implementó los cambios. En test_historial_y_plazo y test_proxima_y_desglose se pueden revisar esos casos.

### Qué dejé dentro del proyecto

Decidí trabajar con la cantidad de plazas por reserva, sin pedir los datos de cada pasajero. Al alcance inicial le agregué la cancelación, un filtro y el resumen administrativo. También pedí que la aplicación pudiera funcionar con Tkinter y ttk si en el computador de la evaluación no estaba disponible CustomTkinter.

Fijé el jueves al mediodía como límite para agregar funciones. Después de revisar la clase 15 hice una excepción para integrar la venta asistida en una rama independiente. Cuando aparecieron los problemas de las dos sesiones, preferí dedicar el cierre a corregirlos. Dejé la preparación de la defensa para después de terminar la entrega.

## Cómo probé las cancelaciones y los cupos
Elegí Valle del Elqui para probar los cupos. Implementé las dos primeras funciones de reglas_benjamin.py y compartí los resultados en el orden en que los obtuve. Codex preparó la plantilla y las pruebas iniciales, integró las funciones en el servicio y amplió las pruebas a partir de esa revisión.

|Momento|Observación|Decisión y evidencia|
|---|---|---|
|Referencia inicial reconstruida|Obtuve 0 de 6 al ejecutar las funciones que devolvían NotImplemented.|Ya había editado el archivo. Reconstruí el punto de partida copiando la plantilla original y practica.py a una carpeta temporal. No fue una ejecución previa sobre el archivo de trabajo.|
|Mi primera implementación|Pasaron 5 de 6. test_doble trató agencia como un estado genérico y respondió «Solo se pueden cancelar reservas confirmadas».|Agrupé cancelada y agencia en ESTADOS_CANCELADOS. Ambas deben responder «Esta reserva ya estaba cancelada».|
|Revisión de mensajes|Se unificó el texto de cupos a propuesta de la IA. Me di cuenta de que con una plaza decía «Solo quedan 1 plazas».|Separé cero, singular y plural. La prueba original de cero solo comprobaba la excepción. La revisión posterior exige también el mensaje.|
|Ampliación|Propuse probar una plaza, solicitud de cero, estado pendiente y fecha posterior a la salida.|Codex añadió esos casos y la prueba de True como cantidad. Los 11 métodos de practica.py pasaron.|
|Integración|Tres plazas para Ana, solicitud de tres rechazada a Luis, dos aceptadas, cancelación de Ana y segundo intento.|test_01_elqui obtuvo 2, 2, 0, 3 y 3 plazas libres. Se retiraron las validaciones provisionales del servicio.|

La primera versión del servicio ya impedía cancelar dos veces. El fallo observado en la práctica afectaba al mensaje para el estado agencia. La doble devolución era un riesgo previsto, no una venta excesiva observada. Los cupos se calculan con las reservas confirmadas. Cancelar cambia el estado en una transacción y no suma plazas a un contador.

## Qué elegí para las contraseñas

Entre la propuesta de usar Argon2id y la alternativa de usar PBKDF2 con sal, elegí PBKDF2 porque podía trabajar con la biblioteca estándar de Python. En la implementación quedó PBKDF2-HMAC-SHA256 con 600.000 iteraciones y una sal aleatoria de 16 bytes por cuenta. En `test_registro` se comprueba que dos personas que eligen la misma contraseña tengan sales y resultados distintos.

También pedí que después de cinco intentos fallidos la cuenta quedara bloqueada por cinco minutos. La duda que me quedó fue si bastaba con cerrar y volver a abrir la base para saltarse ese bloqueo. Más abajo explico cómo lo probé.

La referencia para el costo de PBKDF2 es [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html#pbkdf2). El bloqueo es por cuenta y se conserva en SQLite. No protege contra alguien con acceso directo al archivo. El correo y nombre son legibles en la base. Por eso uso datos de demostración.

## Segunda etapa · Reglas, pruebas y preparación de la defensa

Agregué validar_cancelacion_agencia y validar_contrasena a reglas_benjamin.py. Mantuve las funciones anteriores y definí una lista de nueve contraseñas comunes. Me apoyé en Codex y Claude para entender los términos de seguridad, programar partes que no dominaba y preparar las pruebas y la defensa. También pedí otra revisión del diseño. Algunas correcciones se incorporaron sin que yo las trabajara personalmente. La clase SeguridadBenjamin partió de una plantilla de Codex. Ejecuté las pruebas y compartí los resultados.

| Momento | Resultado y procedencia |
|---|---|
| Inicio en 6071da7 | Comprobé las 21 pruebas anteriores. Codex las ejecutó por separado. |
| Antes de implementar las dos funciones | Informé que los cuatro escenarios de seguridad ya pasaban. Las funciones ausentes provocaron 23 errores contando subpruebas. Este resultado inicial no se reprodujo de forma independiente. |
| Aporte guardado en 87f32b4 | Obtuve 16 de 16 en test_benjamin y 37 de 37 en conjunto. Codex reprodujo las 37 sobre los archivos recibidos. |
| Comprobación del servicio anterior | Codex añadió dos pruebas y constató que el registro aceptaba una clave común y que el servicio rechazaba una cancelación válida de la agencia el día de salida. |
| Integración en 2d95aae | Codex conectó las reglas al registro y a los perfiles e incorporó cancelada_por en SQLite. Pasaron las 42 pruebas, incluidas cinco nuevas de integración. |

### Cómo comprobé las reglas

- CP34b compara la misma fecha con ambos perfiles. El cliente queda fuera de plazo al cumplirse hoy >= salida. La agencia queda fuera al cumplirse hoy > salida y siempre necesita un motivo. La prueba integrada simula el día de salida en Python, ejecuta la operación y vuelve a leer el registro desde otra conexión.
- El rol se obtiene de la sesión. Proporcionar un motivo no convierte a un cliente en administrador. Una cancelación nueva conserva el autor. La migración mantiene sin atribución a las anteriores cuando no consta quién las hizo.
- Cerré y volví a abrir la base después de cinco intentos fallidos. Si usaba otro objeto de servicio con la misma conexión, me quedaba la duda de si el bloqueo persistía al reabrir el archivo. Con el quinto fallo en el segundo 100, la clave correcta se rechaza en 399 y se acepta en 400. El acceso correcto también reinicia los fallos acumulados.
- Las pruebas de cuenta desactivada y administrador sin permiso de reserva confirmaron controles que ya existían. Las pruebas de contraseña comprueban límites, espacios, coincidencias con la lista y que el error no incluya la clave.

## Evidencia reproducible

Para repetir las pruebas de esa etapa uso este comando desde la carpeta de ViajesAventura.

```powershell
python -B -m unittest -v test_sistema practica test_benjamin
```

En 2d95aae se ejecutaron 15 pruebas de sistema, 11 de práctica y 16 de la segunda etapa. Las pruebas se realizaron con datos ficticios. Después revisé las capturas. Me falta probar la aplicación en el equipo de evaluación.


## Qué encontré al revisar las capturas y las pruebas del 17 de diciembre

En Valle del Elqui me costó distinguir dos reservas con las mismas fechas. Mostraría el número en la fila cancelada, el último día para cancelar y los subtotales por destino. También aclararía por qué mantengo el recorrido original aunque se hayan cancelado todas las reservas.

Para el informe tomé los resultados de la ejecución de Codex sobre el ZIP de revisión. Pasaron las 68 pruebas de esa versión. El comando anterior corresponde a una etapa más temprana. En las pruebas adicionales con dos sesiones, Codex consiguió confirmar un viaje con otra fecha al mismo precio y sobrescribir un destino nuevo desde una ficha anterior. El registro también aceptó dos dominios inválidos. En esa revisión dejé los tres casos pendientes de corrección.

Para esta versión de la bitácora, el informe y mis respuestas le pedí a Codex que trabajara la redacción en primera persona a partir de mis mensajes y de los resultados del proyecto.


## Cómo cerré los casos pendientes

Le pedí a Codex que implementara las correcciones y preparara las pruebas. En el primer ensayo de las cuatro pruebas nuevas todavía faltaban los argumentos para enviar las condiciones vistas y la ficha anterior. También fallaron la validación de correos y la comprobación del número de reserva. Después se agregaron dos pruebas de interfaz.

| Qué quería evitar | Qué cambió | Evidencia |
|---|---|---|
| Reservar otra fecha al mismo precio | Desde la pantalla envío la oferta vista. Dentro de la transacción comparo nombre, fechas, destinos en orden y tarifas. Si cambian, vuelvo al catálogo. | test_oferta_modificada y test_confirmacion_desactualizada |
| Sobrescribir Chiloé desde la ficha anterior de Atacama | Antes de guardar o retirar comparo la ficha original con los datos actuales. La comparación depende del contenido. | test_destino_reemplazado |
| Registrar un dominio mal escrito | Reviso cada parte del dominio y los puntos del correo. No compruebo si el buzón existe. | test_correo_dominio |
| Confundir reservas o interpretar el filtro como otro total | Distingo las reservas por número. En el detalle veo el plazo y los importes. Al buscar Vicuña la tabla cambia y el resumen mantiene $220.000. | test_historial_y_plazo y test_filtro_global |

Para la versión 2b545c5 tomé el registro de la copia extraída que probó Codex en Windows. Pasaron 74 pruebas en 68,287 segundos. Las seis de interfaz usaron ventanas ocultas. Me queda revisar la escala y los permisos en el computador de evaluación. En el README dejé el comando completo para repetir la ejecución.


## Por qué mantuve las dos formas de reservar

Cuando revisamos la última clase, Codex me señaló que el ejemplo mostraba a un ejecutivo de ventas. Yo ya tenía la opción de que el cliente reservara por su cuenta. Mi pregunta fue si podíamos dejar las dos. Después de revisar las primeras alternativas, pedí una tercera opción para cada decisión.

- Elegí una ficha sin cuenta para no obligar al cliente a registrarse ni pedirle la contraseña.
- Dejé la cancelación de agencia en manos del administrador. El agente puede consultar sus ventas. El cliente con cuenta conserva su derecho a cancelar dentro del plazo.
- Elegí una cuenta de agente preconfigurada en la demo. No incluí un módulo de personal.
- Pedí reutilizar el catálogo y la identidad visual. Revisé los modos día y noche antes de aprobar la implementación. Para Clientes pedí mejorar el espacio inicial. Ahora puedo buscar por correo y abrir la ficha nueva solo cuando hace falta.
- Mantuve una clase por perfil y los mismos servicios de reserva. Pedí hacer la ampliación en una rama aparte para conservar la versión que ya funcionaba.

Codex implementó el cambio y ejecutó las pruebas. Del registro de d7378a3 obtuve 83 pruebas aprobadas, incluidas ocho de interfaz. El ensayo test_dos_agentes comprueba que un agente no vea las ventas de otro. En test_titular_y_autor la reserva asistida aparece en la cuenta de Ana. Las pruebas de migración comprueban que las reservas anteriores se conserven. El comando actualizado está en el README.

Me queda una limitación. Si una persona tiene una ficha sin cuenta, no puede apropiarse del historial registrando el mismo correo. Para vincularla más adelante tendría que comprobar su identidad.

## Por qué volví a abrir HU07

Con 83 pruebas aprobadas todavía podía perder un cambio de capacidad. Si dejaba abierta una ficha y otra sesión eliminaba el paquete, SQLite podía asignar ese número al siguiente viaje. Al guardar o retirar desde la primera ficha podía afectar al viaje nuevo.

Pedí corregir los tres casos. Codex incorporó una revisión que cambia al crear o modificar el paquete. Si la ficha quedó desactualizada, tengo que recargar y revisar los datos antes de volver a guardar. También se comprobó qué pasa cuando cambia la ruta o la tarifa.

La primera prueba de migración falló porque la base de prueba no tenía la configuración de la versión 4. Codex corrigió esa preparación y repitió las pruebas. En el registro de 708e3f3 quedaron 88 aprobadas, incluidas las cinco de test_revision.py. La que más me sirve para explicar el cambio es test_preserva_capacidad_ajena. Comprueba que se conserve el ajuste de la otra sesión y que pueda volver a editar después de recargar.

## La revisión del informe

Elegí mantener la portada y agregar una página con cuatro capturas de la aplicación. Pedí conservar el calendario y los dos temas porque quería ver cómo se leían las fechas y los cupos con ambos fondos. Codex obtuvo las capturas con datos ficticios. Separé la prueba de Ana y Luis de la operación del agente. En la primera, Ana cancela. En la segunda, su reserva sigue confirmada.

Para las cuentas de empleados preferí explicar cómo preparo al agente y al administrador con demo.py. El registro público solo crea clientes. Decidí dejar fuera la gestión de personal y conservar el alcance que ya había probado.
