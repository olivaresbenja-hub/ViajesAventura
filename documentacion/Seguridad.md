# Verificación de seguridad y límites de uso

**17 de diciembre de 2026 · Código 708e3f3 · I.16, I.19 e I.20**

La aplicación está pensada para demostraciones con datos ficticios. El rol de administrador de la agencia es una propiedad de la cuenta interna. Los permisos sobre archivos corresponden a la cuenta del sistema operativo. Una persona que controle esa cuenta de Windows puede abrir el archivo SQLite fuera del programa.

## Evaluación de decisiones asistidas por IA

| Riesgo | Decisión aplicada | Validación | Riesgo residual |
|---|---|---|---|
| Recuperar contraseñas desde la base | La propuesta inicial mencionaba Argon2id. Se eligió PBKDF2-HMAC-SHA256 de hashlib para mantener el despliegue con Python estándar. Sal aleatoria de 16 bytes, 600.000 iteraciones y comparación con hmac.compare_digest. | test_registro y test_rf01_clave_comun_no_crea_cuenta. La política usa entre 12 y 128 caracteres. | La lista de nueve contraseñas no cubre todas las combinaciones predecibles. Las claves temporales que imprime demo.py no deben incluirse en evidencias. |
| Evitar el bloqueo al reiniciar | Persistir fallos y plazo en usuario. Tras cinco fallos se bloquea la cuenta durante 300 segundos. | test_rf02_bloqueo_reapertura reabre SQLite y comprueba los segundos 399 y 400. | El reloj es local. El registro de correo repetido revela si ya existe una cuenta. |
| Cambiar de identidad o modificar reservas ajenas | Autorización desde sesión y estado de la cuenta. Cancelación por perfil, titular y fecha. | test_permisos, test_rnf02_cuenta_desactivada, test_rf17_autor_de_cancelacion y CP34b. | Las barreras de la interfaz no impiden la edición del archivo por quien disponga de acceso al sistema operativo. |
| Alterar el importe, la ruta o las plazas vendidas | Desde la pantalla de confirmación comparo el nombre, las fechas y cada tramo ordenado con la oferta vista dentro de BEGIN IMMEDIATE. Vuelvo a calcular precio y cupos. Con historial, permitir únicamente cambiar la capacidad válida. Preservar detalle y restricciones SQL. | test_oferta_modificada, test_rf12_historial_y_edicion_concurrente, test_rf12_capacidad_sql, test_concurrencia y test_rf15_reversion. | Los plazos se comprueban en el servicio. No se garantiza protección contra cambios externos al programa. |
| Exponer nombres, correos y copias al compartir el equipo | La auditoría encontró un correo ficticio legible en SQLite. Se añadió verificación local de permisos antes de abrir los datos gestionados por la aplicación. | test_respaldo_con_lector_adicional crea una copia vacía con una regla adicional de lectura para un identificador ficticio. Se rechaza el acceso. test_permisos_antes_de_escribir_o_abrir comprueba la interrupción preventiva. | No hay cifrado integral. El ensayo de permisos se realizó en un directorio temporal. No se inició sesión con una segunda cuenta física ni se probó el equipo de evaluación. |

## Operación de archivos

- Windows usa la carpeta ViajesAventura dentro de LOCALAPPDATA. Para crearla, permisos.py usa Windows PowerShell sin perfiles y una lista de permisos heredable para la cuenta ejecutora, SYSTEM y administradores locales. Se comprueban propietario, posibles enlaces y reglas de acceso de la carpeta y archivos con extensión .db y derivados. Si la comprobación no se completa, la apertura normal se detiene. El código no reescribe permisos de carpetas preexistentes.
- En sistemas POSIX se solicita modo 0700 para la carpeta nueva y 0600 para los archivos de datos creados por la aplicación. Esta variante está pendiente de ensayo fuera de Windows.
- La demo y su reinicio usan demo.db. La instalación prevista usa viajes.db. main.py arranca la demo. La función instalar está probada por separado. El respaldo previo al reinicio es una copia local y comparte el riesgo de pérdida del disco.
- Si falla la comprobación, conservar la base y revisar los permisos de su carpeta con el responsable del equipo. No ejecutar como administrador para eludir el error. Usar cuentas y datos ficticios en la evaluación. No distribuir bases personales, copias ni salidas con claves.
- Para una operación real faltaría evaluar cifrado de los datos en reposo, gestión de claves, retención de copias y recuperación en otro equipo. El cifrado de toda la base quedó fuera del alcance académico.

## Referencia técnica

El comportamiento de creación de carpetas con permisos explícitos se contrastó con [DirectoryInfo.Create de Microsoft](https://learn.microsoft.com/en-us/dotnet/api/system.io.directoryinfo.create?view=netframework-4.8.1). La evidencia de funcionamiento procede de los ensayos locales.

## Qué revisé al cerrar la versión

En el formulario de destinos comparo los campos que cargué con la fila actual antes de guardar o retirar. Si el identificador se reutilizó y los datos cambiaron, rechazo la operación. La comparación de contenido no distingue dos filas idénticas. En el catálogo comparo la oferta dentro de la transacción y valido de nuevo la disponibilidad. El cambio de plazas libres por otra compra no invalida la oferta si todavía hay suficientes.

Los métodos internos conservan la llamada directa para pruebas y operaciones sin pantalla. En una nueva interfaz tendría que pasar también la oferta y la ficha originales para proteger la confirmación. Comprobé los escenarios con ayuda de Codex en test_destino_reemplazado, test_confirmacion_desactualizada y test_oferta_modificada. Para las cuentas limité el registro a un formato ASCII habitual. La prueba test_correo_dominio comprueba estructura, sin confirmar que el buzón exista.

## Ventas asistidas

Limité al agente a buscar por correo exacto y consultar sus ventas. La respuesta incluye nombre, identificador de ficha y correo. Un agente autorizado podría averiguar si un correo existe. No incorporé búsquedas masivas ni acceso al historial completo. La ficha sin cuenta no permite iniciar sesión ni vincularse por coincidencia de correo. Para activarla más adelante habría que verificar la identidad. En la versión de demostración no ofrezco esa vinculación.

## Riesgos de la venta asistida y del catálogo

Limité la búsqueda del agente al correo completo. Aun así, un agente que conozca esa dirección puede comprobar si existe una ficha. El correo por sí solo no acredita identidad. Impedí vincular una ficha existente desde el registro público y limité la consulta de ventas al agente que las creó.

En RF12 y RF13 comprobé con dos conexiones que una ficha antigua no pueda modificar ni retirar otro paquete con el mismo número. También protegí el cambio de capacidad. La revisión de la ficha evita conflictos entre sesiones. Para autorizar la operación vuelvo a comprobar el perfil.
