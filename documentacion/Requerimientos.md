# Viajes Aventura · Requerimientos y criterios de aceptación

**TI3021 · ES4 · 17 de diciembre de 2026 · Código de referencia 708e3f3**

La agencia necesita saber qué puede vender, a qué precio y quién tiene una reserva. El administrador opera el catálogo. El cliente puede reservar desde su cuenta o pedir al agente que reserve a su nombre. El sistema de escritorio utiliza Python y una base SQLite local. La demostración incluye dos viajes de Chile y cuentas ficticias.

## Necesidades del caso

| ID | Problema planteado | Resultado observable | Cobertura |
|---|---|---|---|
| P1 | Falta de control sobre los destinos | Una baja deja de ofrecer las salidas afectadas y conserva el historial. | RF05–08, RF11 |
| P2 | Dificultad para armar y cotizar paquetes | El orden se conserva y la suma de tramos determina la tarifa. | RF09–14, RNF03 |
| P3 | Registro y seguimiento manual de reservas | Una operación confirmada conserva precio, detalle y titular al reabrir. | RF15–22, RNF03–04 |
| P4 | Exposición de datos de clientes | Se autentica y autoriza cada operación sensible. Los archivos se verifican antes de usarlos. | RF01–04, RF16, RF22, RNF01–02 y RNF08 |
| P5 | Tiempo dedicado a tareas manuales | El cliente filtra viajes y la agencia consulta plazas e importes. | RF10, RF14, RF18, RNF05–07 |

## Prioridades y alcance

**M · Imprescindible.** La guía lo pide directamente o su ausencia permite perder información, vender plazas inexistentes o acceder a datos ajenos. **A · Alta.** Mejora la operación y completa el alcance acordado. Depende de una función imprescindible. Ambas categorías están incluidas en el proyecto.

Adopté como reglas del proyecto los viajes nacionales, CLP enteros, plazos por perfil, bajas según dependencias, cupo sin reservas parciales y conservación de precios. El requisito de la guía de gestionar reservas se resuelve con confirmación, consulta y cancelación trazable. La eliminación física de reservas queda excluida. El importe a devolver es un cálculo informativo. La aplicación no procesa pagos.

### Cuentas de empleados

En la demostración preparo las cuentas de agente y administrador con demo.py. El formulario público solo registra clientes. Para incorporar la cuenta de agente en una demo anterior uso la opción --agregar-agente. No incluí una pantalla para contratar, dar de baja o cambiar los permisos de empleados. La ficha de un titular tampoco otorga acceso al programa.

## Requisitos funcionales

Cada fila expresa la acción del sistema y una comprobación concreta. CU identifica la interacción del diagrama 01.

| ID | Prioridad y origen | Actor · caso | Acción requerida | Criterio de aceptación |
|---|---|---|---|---|
| RF01 | M · P4 | Visitante · CU01 | Registrar un cliente con nombre, correo y contraseña. | Rechazar nombre vacío, correo inválido, duplicado normalizado o clave inadmisible. El alta pública asigna cliente. Valido hasta 254 caracteres, parte local de hasta 64 sin segmentos vacíos, dominio con etiquetas de 1 a 63 sin guiones en los extremos y terminación alfabética de 2 a 63. Uso un subconjunto ASCII sin comprobar la existencia del buzón. |
| RF02 | M · P4 | Usuario · CU02 | Abrir sesión con credenciales de una cuenta activa. | Al quinto fallo bloquear 300 s. La clave correcta no abre antes del vencimiento. El acceso correcto reinicia los fallos. |
| RF03 | M · P4 | Usuario · CU02 | Cerrar la sesión y volver al acceso. | Retirar las vistas privadas y rechazar la siguiente consulta privada sin autenticar. |
| RF04 | M · P4 | Sistema · CU02 | Verificar rol y actividad en los servicios. | Un cliente no administra y un administrador no reserva. Una cuenta desactivada pierde el permiso aunque estuviera conectada. |
| RF05 | M · P1 | Administrador · CU03 | Crear destinos de Chile con nombre, descripción opcional y costo unitario. | El costo es entero entre 1 y 1.000.000.000 CLP. Rechazar nombre vacío o repetido sin distinguir mayúsculas. |
| RF06 | M · P1 | Administrador · CU03 | Editar el destino, su tarifa y reactivarlo al guardar. | Si la ficha abierta difiere del registro actual, rechazo la edición o baja y pido volver al listado. Una reserva previa conserva el nombre y la tarifa contratados por tramo. |
| RF07 | M · P1 | Administrador · CU03 | Retirar un destino según su uso. | Sin itinerario se elimina. Con referencias queda inactivo y se informa el resultado. |
| RF08 | M · P1 | Administrador · CU04 | Listar destinos con precio y estado. | El administrador distingue inactivos. El cliente consulta destinos a través de paquetes disponibles en CU06. |
| RF09 | M · P2 | Administrador · CU05 | Crear un viaje con nombre, fechas, cupo y ruta ordenada. | Exigir de 2 a 100 destinos distintos y activos, cupo entero de 1 a 10.000 y regreso igual o posterior a la salida. |
| RF10 | M · P2 | Tres perfiles · CU05–07 y CU13 | Sumar tarifas vigentes y recalcular antes de guardar. | La Serena a $30.000 y Vicuña a $20.000 suman $50.000 por persona. Si cambia el precio, rechazar la operación anterior e informar el nuevo total. |
| RF11 | M · P2 | Administrador · CU05 | Publicar solo paquetes válidos. | Una salida de hoy, pasada, archivada o con destinos inactivos queda fuera de la oferta. El borrador es transitorio dentro de la transacción. |
| RF12 | M · P2 | Administrador · CU05 | Editar condiciones según el historial. | Rechazar una edición si la revisión cambió, incluso si se reutilizó el identificador. Sin historial se puede cambiar la ruta. Con cualquier reserva, incluso cancelada, se conservan nombre, fechas y recorrido. Solo se ajusta el cupo de una salida válida sin bajar de lo vendido. |
| RF13 | A · P2 | Administrador · CU05 | Retirar un paquete según sus reservas. | Comprobar la revisión antes de retirar. Si cambió, pedir recargar. Sin historial se eliminan paquete y tramos. Con historial se archiva y se preservan las reservas. |
| RF14 | M · P2 y P5 | Cliente · CU06 | Consultar y filtrar por nombre del viaje o destino. | Mostrar recorrido, fechas, precio y plazas. Una salida agotada indica su estado y no ofrece reservar. |
| RF15 | M · P3 | Cliente · CU07 | Confirmar una cantidad entera positiva para el titular autenticado. | Tres plazas a $50.000 generan $150.000 y un desglose. Si quedan dos, pedir tres no crea registros ni consume cupos. Desde el catálogo exijo revisar de nuevo el viaje si cambia el nombre, una fecha, la ruta ordenada o una tarifa, aunque el precio total siga igual. |
| RF16 | M · P3 y P4 | Cliente · CU08 | Mostrar solo el historial propio, la próxima salida y el detalle. | Tras reabrir se conservan plazas, tarifas, total y estado. Luis no ve la reserva de Ana. Identifico cada reserva por número y estado. Muestro el valor por persona, subtotales y plazo de cancelación cuando corresponde. Una cancelación no se destaca como próxima salida. |
| RF17 | A · P3 | Cliente · CU09 | Cancelar una reserva propia confirmada antes del día de salida. | Liberar las plazas una vez y conservar el registro. Rechazar otro titular, cancelación doble y fecha igual o posterior a la salida. |
| RF18 | A · P3 y P5 | Administrador · CU10 | Consultar reservas, ocupación de 14 días y totales confirmados. | El filtro por viaje o destino modifica la tabla. El resumen conserva el total global y excluye canceladas. El importe corresponde a reservas, no a pagos. |
| RF19 | A · P3 | Administrador · CU11 | Cancelar como agencia hasta el día de salida inclusive. | Exigir motivo, conservar autor y hora UTC, liberar cupos una vez y mostrar el total a devolver. Rechazar después de la salida. |
| RF20 | M · P3 | Agente · CU12 | Buscar por correo completo o guardar nombre y correo sin cuenta. | Si la ficha existe, reutilizarla. Rechazar duplicados y no crear credenciales ni permitir la apropiación por registro público. |
| RF21 | M · P3 | Agente · CU13 | Confirmar para una ficha activa o sin cuenta usando el catálogo. | Guardar titular y autor. Aplicar los mismos cupos y tarifas que en autoservicio. El titular con cuenta puede consultar la reserva. |
| RF22 | M · P4 | Agente · CU14 | Consultar solo las ventas de la sesión del agente. | Otro agente no ve la venta. Ningún agente puede cancelar ni administrar el catálogo. El administrador puede consultar el autor. |

## Requisitos no funcionales

| ID | Prioridad y origen | Atributo | Condición verificable |
|---|---|---|---|
| RNF01 | M · P4 | Credenciales | Derivar con PBKDF2-HMAC-SHA256, 600.000 iteraciones y sal individual aleatoria de 16 bytes. Claves iguales producen resultados distintos. Admitir de 12 a 128 caracteres. Rechazar claves formadas solo por espacios y las nueve de la lista local sin distinguir mayúsculas. |
| RNF02 | M · P4 | Autorización | Obtener la identidad de la sesión. Verificar permisos y titularidad en la operación del servicio, aunque se invoque sin interfaz. |
| RNF03 | M · P2 y P3 | Integridad | Parametrizar valores SQL y activar claves foráneas por conexión. Dos solicitudes por la última plaza producen una sola confirmación. Un error revierte reserva y detalle. |
| RNF04 | M · P3 | Persistencia | Reabrir la base sin perder registros. Migrar v2, v3 o v4 a v5 con copia previa si hay usuarios. Mantener separadas la demostración y la instalación. |
| RNF05 | A · P5 | Rendimiento | En el equipo de prueba, al menos 19 de 20 consultas del servicio deben tardar menos de 2 s con 1.000 paquetes de dos tramos. La medición excluye el tiempo de dibujo de la ventana. |
| RNF06 | M · P5 | Usabilidad | Presentar validaciones en español y permitir corregir antes de confirmar. Mostrar total actualizado y deshabilitar cantidades fuera del cupo. Confirmar bajas y cancelaciones. |
| RNF07 | M · P5 | Mantenibilidad | Ejecutar pruebas de dominio, servicios y persistencia sin Tk. Mantener correspondencia entre el UML y las clases implementadas. |
| RNF08 | M · P4 | Privacidad local | Crear la carpeta privada y revisar los permisos de la base y copias antes del uso normal. Rechazar permisos adicionales de lectura. Excluir credenciales y datos reales del paquete entregado. |

## Prueba de aceptación transversal · Valle del Elqui

| Operación | Resultado | Libres |
|---|---|---:|
| Estado inicial | Dos destinos a $50.000 por persona | 5 |
| Ana confirma tres | Total $150.000 | 2 |
| Luis solicita tres | Se rechaza la solicitud completa. Su historial sigue vacío. | 2 |
| Luis confirma dos | Total $100.000 | 0 |
| Ana cancela a tiempo | Su reserva queda cancelada y la de Luis sigue confirmada. | 3 |
| Ana repite la cancelación | Se informa que ya estaba cancelada. | 3 |

La prueba automatizada es `test_sistema.Sistema.test_01_elqui`. La fecha de negocio se toma del reloj local del equipo de la agencia. El registro de cancelación usa UTC. Consultar [matriz de comprobaciones](Matriz.md) y [modelos](Modelo.md).
